"""Run a real FastAPI smoke test against a disposable synthetic SQLite database."""
import importlib.util
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    packages = (
        "fastapi", "uvicorn", "sqlalchemy", "argon2", "pydantic_settings", "email_validator",
    )
    missing = [name for name in packages if importlib.util.find_spec(name) is None]
    if missing:
        print("BLOCKED: missing dependencies: " + ", ".join(missing))
        return 2
    sys.path.insert(0, str(ROOT / "backend"))
    from app.modules.food.import_catalog import import_catalog
    from migrations.bootstrap import bootstrap
    from create_test_account import provision_test_account

    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bite-smoke-", dir=cache) as directory:
        db_path = Path(directory) / "smoke.db"
        bootstrap(db_path)
        import_catalog(db_path, {
            "canteens": [{
                "id": 1, "name": "[DEMO] Smoke venue", "area": "Synthetic", "description": "",
                "source": "Automated startup test fixture", "is_demo": True,
            }],
            "dishes": [
                {"id": 1, "canteen_id": 1, "name": "[DEMO] Rice", "description": "",
                 "price_twd": 60, "diet": "vegan", "tags": ["rice"], "available": True,
                 "source": "Automated startup test fixture", "is_demo": True},
                {"id": 2, "canteen_id": 1, "name": "[DEMO] Noodles", "description": "",
                 "price_twd": 80, "diet": "vegetarian", "tags": ["noodles"], "available": True,
                 "source": "Automated startup test fixture", "is_demo": True},
            ],
        })
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        environment = {**os.environ, "DATABASE_URL": "sqlite:///" + db_path.as_posix()}
        log_path = Path(directory) / "uvicorn.log"
        with log_path.open("w", encoding="utf-8") as log:
            process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "app.main:app",
                 "--host", "127.0.0.1", "--port", str(port)],
                cwd=ROOT / "backend", env=environment, stdout=log, stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            url = f"http://127.0.0.1:{port}/api/v1"

            def request(method, path, body=None, token=None, expected=200):
                headers = {"Content-Type": "application/json"}
                if token:
                    headers["Authorization"] = "Bearer " + token
                data = json.dumps(body).encode() if body is not None else None
                req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
                try:
                    response = urllib.request.urlopen(req, timeout=5)
                except urllib.error.HTTPError as error:
                    response = error
                with response:
                    if response.status != expected:
                        raise AssertionError(
                            f"{method} {path}: expected {expected}, got {response.status}"
                        )
                    payload = response.read()
                    return json.loads(payload) if payload else None

            try:
                deadline = time.monotonic() + 20
                while True:
                    if process.poll() is not None:
                        raise RuntimeError("FastAPI exited during startup")
                    try:
                        assert request("GET", "/health")["status"] == "ok"
                        break
                    except (OSError, AssertionError):
                        if time.monotonic() >= deadline:
                            raise RuntimeError("FastAPI startup timed out") from None
                        time.sleep(0.2)
                request("GET", "/auth/me", expected=401)
                credential_path = Path(directory) / "test-account.json"
                provisioned = provision_test_account(url, credential_path)
                assert provisioned["outcome"] == "created"
                reused = provision_test_account(url, credential_path)
                assert reused["outcome"] == "reused"
                assert reused["user_id"] == provisioned["user_id"]
                test_credentials = json.loads(credential_path.read_text(encoding="utf-8"))
                test_session = request("POST", "/auth/login", {
                    "email": test_credentials["email"], "password": test_credentials["password"],
                })
                assert request("GET", "/auth/me", token=test_session["access_token"])["id"] == provisioned["user_id"]
                request("POST", "/auth/logout", token=test_session["access_token"], expected=204)
                credentials = {"email": "smoke@example.com", "password": "synthetic-smoke-password"}
                registered = request("POST", "/auth/register", {
                    **credentials, "display_name": "Synthetic smoke account",
                }, expected=201)
                logged_in = request("POST", "/auth/login", credentials)
                assert logged_in["user"]["id"] == registered["user"]["id"]
                token = logged_in["access_token"]
                page = request("GET", "/food/dishes?diet=vegetarian", token=token)
                assert page["total"] == 2
                assert all(dish["is_demo"] for dish in page["items"])
                assert request("GET", "/food/dishes?q=%25", token=token)["total"] == 0
                plan = request("POST", "/food/planner", {
                    "budget_twd": 140, "meals": 2, "diet": "vegetarian",
                    "preferred_tags": ["rice"],
                }, token)
                assert plan["options"][0]["total_twd"] == 140
                assert len({dish["id"] for dish in plan["options"][0]["dishes"]}) == 2
                no_match = request("POST", "/food/planner", {
                    "budget_twd": 139, "meals": 2,
                }, token)
                assert no_match["options"] == [] and no_match["no_match_reason"]
                profile = request("PATCH", "/auth/me", {
                    "display_name": "Updated smoke account", "bio": "Synthetic only",
                }, token)
                assert profile["display_name"] == "Updated smoke account"
                request("POST", "/auth/logout", token=token, expected=204)
                request("GET", "/auth/me", token=token, expected=401)
                request("GET", "/auth/me", token=registered["access_token"])
                request(
                    "POST", "/auth/logout", token=registered["access_token"], expected=204,
                )
                print("PASS: real FastAPI startup, auth, test-account create/reuse, SQLite catalog, planner, profile and revocation.")
                return 0
            except (OSError, AssertionError, RuntimeError) as error:
                print("FAILED: " + str(error))
                return 1
            finally:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
