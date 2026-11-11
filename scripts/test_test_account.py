"""Local HTTP behavior tests; this fake API does not verify FastAPI or Argon2."""
import contextlib
import io
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from create_test_account import (
    TEST_USERNAME,
    ProvisionError,
    main,
    provision_test_account,
    saved_credentials,
)


class TestProvisioning(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name) / "test-account.json"
        self.users = {}
        self.sessions = {}
        self.requests = []
        self.fault = None
        case = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reply(self, status, body=None):
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                if body is not None:
                    self.wfile.write(json.dumps(body).encode())

            def do_GET(self):
                case.requests.append(("GET", self.path))
                if self.path == "/api/v1/health":
                    if case.fault == "health":
                        return self.reply(503, {"status": "unavailable"})
                    if case.fault == "bad_json":
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(b"invalid JSON")
                        return
                    if case.fault == "redirect":
                        self.send_response(302)
                        self.send_header("Location", case.url + "/unexpected")
                        self.end_headers()
                        return
                    return self.reply(200, {"status": "ok", "schema_version": "0017",
                                           "together_confirmation_mode": "test"})
                if self.path == "/api/v1/auth/me":
                    token = self.headers.get("Authorization", "").removeprefix("Bearer ")
                    user = case.sessions.get(token)
                    if user is None:
                        return self.reply(401, {})
                    return self.reply(200, {"id": "wrong", "username": "other@example.com"}
                                      if case.fault == "profile" else user)
                self.reply(404, {})

            def do_POST(self):
                case.requests.append(("POST", self.path))
                length = int(self.headers.get("Content-Length", "0"))
                data = json.loads(self.rfile.read(length)) if length else {}
                if self.path == "/api/v1/auth/logout":
                    token = self.headers.get("Authorization", "").removeprefix("Bearer ")
                    case.sessions.pop(token, None)
                    return self.reply(204)
                if self.path == "/api/v1/auth/register":
                    if case.fault == "register":
                        return self.reply(422, {"error": {"message": data.get("password")}})
                    if data["username"] in case.users:
                        return self.reply(409, {})
                    case.users[data["username"]] = {"id": "test-user-id",
                        "username": data["username"], "password": data["password"],
                        "display_name": data["username"]}
                    status = 201
                elif self.path == "/api/v1/auth/login":
                    stored = case.users.get(data["username"])
                    if stored is None or stored["password"] != data["password"]:
                        return self.reply(401, {})
                    status = 200
                else:
                    return self.reply(404, {})
                user = {key: value for key, value in case.users[data["username"]].items()
                        if key != "password"}
                token = "synthetic-" + "x" * 40
                case.sessions[token] = user
                self.reply(status, {"access_token": token, "user": user})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/api/v1"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.directory.cleanup()

    def provision(self):
        return provision_test_account(self.url, self.path)

    def test_creates_account_via_api_verifies_identity_and_revokes_session(self):
        result = self.provision()
        self.assertEqual(result["outcome"], "created")
        self.assertEqual(result["username"], TEST_USERNAME)
        credentials = json.loads(self.path.read_text())
        self.assertGreaterEqual(len(credentials["password"]), 24)
        self.assertEqual(set(credentials), {"username", "password"})
        self.assertEqual(self.sessions, {})
        self.assertIn(("GET", "/api/v1/auth/me"), self.requests)
        self.assertIn(("POST", "/api/v1/auth/logout"), self.requests)

    def test_repeat_setup_reuses_same_account_and_preserves_credentials(self):
        self.provision()
        previous = self.path.read_bytes()
        account = dict(self.users[TEST_USERNAME])
        result = self.provision()
        self.assertEqual(result["outcome"], "reused")
        self.assertEqual(self.users[TEST_USERNAME], account)
        self.assertEqual(self.path.read_bytes(), previous)
        self.assertEqual(self.sessions, {})

    def test_existing_unrelated_password_never_reset(self):
        self.users[TEST_USERNAME] = {"id": "other-id", "username": TEST_USERNAME,
            "display_name": "Existing", "password": "different-password"}
        existing = dict(self.users[TEST_USERNAME])
        with self.assertRaisesRegex(ProvisionError, "Preserved the existing account"):
            self.provision()
        self.assertEqual(self.users[TEST_USERNAME], existing)

    def test_failed_health_does_not_write_credentials_or_call_register(self):
        self.fault = "health"
        with self.assertRaisesRegex(ProvisionError, "health"):
            self.provision()
        self.assertFalse(self.path.exists())
        self.assertEqual(self.users, {})

    def test_invalid_credentials_preserved_without_overwrite(self):
        self.path.write_text('{"password":"short"}', encoding="utf-8")
        previous = self.path.read_bytes()
        with self.assertRaisesRegex(ProvisionError, "Preserved"):
            self.provision()
        self.assertEqual(self.path.read_bytes(), previous)
        self.assertEqual(self.users, {})

    def test_setup_does_not_send_credentials_to_external_or_redirected_api(self):
        for url in ["http://example.com/api/v1", "http://user@localhost/api/v1",
                    "http://localhost/api/v1?token=x", "http://localhost/unexpected"]:
            with self.subTest(url=url), self.assertRaisesRegex(ProvisionError, "loopback"):
                provision_test_account(url, self.path)
        self.fault = "redirect"
        with self.assertRaises(ProvisionError):
            self.provision()
        self.assertEqual(self.requests, [("GET", "/api/v1/health")])
        self.assertFalse(self.path.exists())

    def test_identity_failure_still_revokes_verification_session(self):
        self.fault = "profile"
        with self.assertRaisesRegex(ProvisionError, "identity"):
            self.provision()
        self.assertEqual(self.sessions, {})

    def test_bad_json_does_not_create_account(self):
        self.fault = "bad_json"
        with self.assertRaisesRegex(ProvisionError, "JSON"):
            self.provision()
        self.assertFalse(self.path.exists())

    def test_api_error_does_not_expose_password(self):
        self.fault = "register"
        with self.assertRaisesRegex(ProvisionError, "HTTP 422") as error:
            self.provision()
        credentials = json.loads(self.path.read_text())
        self.assertNotIn(credentials["password"], str(error.exception))

    def test_cli_reports_credential_path_without_printing_password_or_token(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main(["--api-url", self.url, "--credentials-file", str(self.path)])
        self.assertEqual(result, 0)
        credentials = json.loads(self.path.read_text())
        self.assertIn(str(self.path.resolve()), output.getvalue())
        self.assertNotIn(credentials["password"], output.getvalue())
        self.assertNotIn("synthetic-" + "x" * 40, output.getvalue())

    def test_credentials_are_random_and_never_replaced(self):
        first = saved_credentials(self.path)
        second = saved_credentials(Path(self.directory.name) / "second.json")
        self.assertNotEqual(first["password"], second["password"])
        self.assertEqual(first, saved_credentials(self.path))


if __name__ == "__main__":
    unittest.main()
