"""Run rendered Expo workflows against disposable local API/data (Edge required).

First export the web bundle for EXPO_PUBLIC_API_URL=http://127.0.0.1:8765/api/v1:
cd apps/client; npm run export:web -- --output-dir artifacts/web
"""
import functools
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.path.insert(0, str(ROOT / "backend"))
    import uvicorn
    from alembic import command
    from alembic.config import Config
    from PIL import Image
    from sqlalchemy.orm import sessionmaker

    from app.core.config import settings
    from app.core.database import build_engine, get_db
    from app.main import create_app
    from app.modules.food.import_catalog import import_catalog

    bundle = ROOT / "apps/client/artifacts/web"
    if not (bundle / "index.html").is_file():
        print("BLOCKED: build the test web bundle for port 8765 first.")
        return 2
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bite-browser-", dir=cache) as directory:
        directory = Path(directory)
        assert directory.resolve().parent == cache.resolve()
        db_path = directory / "web.db"
        config = Config(str(ROOT / "backend/alembic.ini"))
        config.set_main_option("script_location", str(ROOT / "backend/migrations"))
        config.set_main_option("sqlalchemy.url", "sqlite:///" + db_path.as_posix())
        command.upgrade(config, "head")
        import_catalog(db_path, json.loads((ROOT / "docs/data/demo-catalog.json").read_text()))
        photo = directory / "synthetic-photo.png"
        Image.new("RGB", (160, 120), "#d8c8ed").save(photo)
        settings.media_directory = str(directory / "media")
        settings.cors_origins = ["http://127.0.0.1:8766"]
        engine = build_engine("sqlite:///" + db_path.as_posix())
        factory = sessionmaker(bind=engine, expire_on_commit=False)
        from app.modules.food.models import CanteenLocation, Shop

        # Explicitly synthetic GPS is used only in this disposable browser database.
        with factory() as db:
            for identifier in (900001, 900002):
                db.add(CanteenLocation(canteen_id=identifier, latitude=24.8,
                    longitude=120.9 if identifier == 900001 else 120.91,
                    radius_m=100, source="synthetic browser-test GPS fixture"))
            for identifier in (900001, 900002):
                db.add(Shop(id=identifier, canteen_id=900001,
                    name=f"[DEMO] Test shop {identifier - 900000}",
                    source="synthetic browser-test fixture", is_demo=True))
            db.commit()
        app = create_app(engine)

        def test_db():
            with factory() as db:
                yield db
        app.dependency_overrides[get_db] = test_db

        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def end_headers(self):
                if self.path.startswith("/_expo/") or self.path.startswith("/assets/"):
                    self.send_header("Cache-Control", "public, max-age=31536000, immutable")
                super().end_headers()

            def do_GET(self):
                if not Path(self.translate_path(self.path)).is_file():
                    self.path = "/index.html"
                super().do_GET()

        web = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 8766), functools.partial(QuietHandler, directory=str(bundle)),
        )
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8765,
                                               log_level="warning", access_log=False))
        threads = [threading.Thread(target=server.run, daemon=True),
                   threading.Thread(target=web.serve_forever, daemon=True)]
        for thread in threads:
            thread.start()
        try:
            env = {**os.environ, "BITE_WEB_PHOTO": str(photo),
                   "BITE_SCREENSHOTS": str(cache / "web-screenshots")}
            suite = os.environ.get("BITE_WEB_SUITE", "social-v2")
            if suite not in {"workflows", "ui-review", "social-v2", "account-together-polish"}:
                raise ValueError("Unknown browser suite")
            if suite == "account-together-polish":
                env["BITE_WEB_HTTP"] = "1"
            result = subprocess.run(["node", f"e2e/{suite}.mjs"], cwd=ROOT / "apps/client",
                                    env=env, timeout=300, check=False)
            return result.returncode
        finally:
            server.should_exit = True
            web.shutdown()
            web.server_close()
            for thread in threads:
                thread.join(timeout=10)
                if thread.is_alive():
                    raise RuntimeError("Test server did not stop")
            app.dependency_overrides.clear()
            engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
