"""Run a real FastAPI smoke test against a disposable synthetic SQLite database."""
import importlib.util
import json
import socket
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    packages = (
        "fastapi", "uvicorn", "sqlalchemy", "argon2", "pydantic_settings", "email_validator", "PIL",
    )
    missing = [name for name in packages if importlib.util.find_spec(name) is None]
    if missing:
        print("BLOCKED: missing dependencies: " + ", ".join(missing))
        return 2
    sys.path.insert(0, str(ROOT / "backend"))
    import uvicorn
    from alembic import command
    from alembic.config import Config
    from create_test_account import provision_test_account
    from sqlalchemy.orm import sessionmaker

    from app.core.database import build_engine, get_db
    from app.main import create_app
    from app.modules.food.import_catalog import import_catalog

    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bite-smoke-", dir=cache) as directory:
        db_path = Path(directory) / "smoke.db"
        config = Config(str(ROOT / "backend/alembic.ini"))
        config.set_main_option("script_location", str(ROOT / "backend/migrations"))
        config.set_main_option("sqlalchemy.url", "sqlite:///" + db_path.as_posix())
        command.upgrade(config, "head")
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
        # A Windows virtualenv executable can be a redirector: terminating its
        # launcher does not guarantee that the server child released SQLite.
        # Own the server thread and test engine explicitly, then close both.
        engine = build_engine("sqlite:///" + db_path.as_posix())
        factory = sessionmaker(bind=engine, expire_on_commit=False)
        app = create_app(engine)
        def test_db():
            with factory() as db:
                yield db
        app.dependency_overrides[get_db] = test_db
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port,
                                               log_level="warning"))
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        try:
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
                    if not thread.is_alive():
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
                verified_user = request("GET", "/auth/me", token=test_session["access_token"])
                assert verified_user["id"] == provisioned["user_id"]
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
                print("PASS: real FastAPI startup, auth, test-account create/reuse, "
                      "SQLite catalog, planner, profile and revocation.")
                return 0
            except (OSError, AssertionError, RuntimeError) as error:
                print("FAILED: " + str(error))
                return 1
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            if thread.is_alive():
                raise RuntimeError("Smoke server did not stop; temporary database preserved")
            app.dependency_overrides.clear()
            engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
