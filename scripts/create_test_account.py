"""Create/reuse a local test account through the existing authenticated API.

Never resets passwords or changes permissions. Credentials are generated once
and saved in an ignored local file; access tokens are never persisted.
"""
import argparse
import json
import os
import secrets
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
TEST_EMAIL = "test.account@example.com"
DEFAULT_FILE = ROOT / ".local" / "test-account.json"


class ProvisionError(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def local_api_url(value):
    parsed = urlsplit(value)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in {"localhost", "127.0.0.1", "::1"}
        or parsed.username or parsed.password or parsed.query or parsed.fragment
        or parsed.path.rstrip("/") != "/api/v1"
    ):
        raise ProvisionError("Test account setup requires a loopback /api/v1 HTTP URL.")
    return value.rstrip("/")


def api_request(base_url, method, path, body=None, token=None):
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(
        base_url + path, method=method, headers=headers,
        data=json.dumps(body).encode() if body is not None else None,
    )
    # Ignore system proxies for local requests; never forward credentials on redirects.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        try:
            response = opener.open(request, timeout=5)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            raw = response.read(65537)
            if len(raw) > 65536:
                raise ProvisionError("Local API returned an oversized response.")
            try:
                payload = json.loads(raw) if raw else None
            except ValueError:
                raise ProvisionError("Local API returned an invalid JSON response.") from None
            return response.status, payload
    except OSError:
        raise ProvisionError(
            "Cannot reach FastAPI. Start the backend first; see docs/RUNNING.md."
        ) from None


def saved_credentials(path):
    path = Path(path)
    if path.is_symlink():
        raise ProvisionError("Refusing a symlink for local test credentials.")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        generated = {
            "email": TEST_EMAIL,
            "password": secrets.token_urlsafe(24),
            "display_name": "BITE Test Account",
        }
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass  # Another invocation won; read its existing credentials below.
        else:
            with os.fdopen(descriptor, "w", encoding="utf-8") as file:
                json.dump(generated, file, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
    try:
        if path.stat().st_size > 2048:
            raise ValueError("Oversized credentials")
        data = json.loads(path.read_text(encoding="utf-8"))
        if (
            not isinstance(data, dict)
            or set(data) != {"email", "password", "display_name"}
            or data["email"] != TEST_EMAIL
            or not isinstance(data["password"], str)
            or not 10 <= len(data["password"]) <= 128
            or not isinstance(data["display_name"], str)
            or not 1 <= len(data["display_name"].strip()) <= 60
        ):
            raise ValueError("Invalid credentials")
    except (OSError, ValueError):
        raise ProvisionError(
            "Local test credentials are invalid. Preserved the file without overwriting it."
        ) from None
    return data


def provision_test_account(base_url="http://127.0.0.1:8000/api/v1", credentials_path=DEFAULT_FILE):
    base_url = local_api_url(base_url)
    status, health = api_request(base_url, "GET", "/health")
    if status != 200 or health != {"status": "ok", "schema_version": "0005"}:
        raise ProvisionError("FastAPI health/schema check failed; test account was not changed.")
    credentials = saved_credentials(credentials_path)
    status, session = api_request(base_url, "POST", "/auth/register", credentials)
    outcome = "created"
    if status == 409:
        outcome = "reused"
        status, session = api_request(base_url, "POST", "/auth/login", {
            "email": credentials["email"], "password": credentials["password"],
        })
        if status == 401:
            raise ProvisionError(
                "This test email already has another password. Preserved the existing account."
            )
    if status not in {200, 201}:
        raise ProvisionError(f"Test account setup failed (HTTP {status}); no account was reset.")
    if (
        not isinstance(session, dict)
        or not isinstance(session.get("access_token"), str)
        or len(session["access_token"]) < 32
    ):
        raise ProvisionError("Local API returned an invalid session.")
    token = session["access_token"]
    try:
        status, user = api_request(base_url, "GET", "/auth/me", token=token)
        if (
            status != 200 or not isinstance(user, dict)
            or user.get("email") != credentials["email"]
            or not user.get("id")
            or user.get("id") != session.get("user", {}).get("id")
        ):
            raise ProvisionError("Could not verify the test account's identity.")
    finally:
        logout_status, _ = api_request(base_url, "POST", "/auth/logout", token=token)
        if logout_status != 204:
            raise ProvisionError("Test-account verification session could not be revoked.")
    return {"outcome": outcome, "email": credentials["email"], "user_id": user["id"],
            "credentials_path": str(Path(credentials_path).resolve())}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--credentials-file", type=Path, default=DEFAULT_FILE)
    args = parser.parse_args(argv)
    try:
        result = provision_test_account(args.api_url, args.credentials_file)
    except (ProvisionError, OSError) as error:
        print("BLOCKED: " + str(error))
        return 1
    print(f"Test account {result['outcome']}: {result['email']}")
    print("Permissions: access to all currently implemented account/food/planner features.")
    print("No administrator role exists in the current schema.")
    print("Password saved locally in " + result["credentials_path"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
