"""Network-isolated browser QA: real FastAPI via stdio, disposable DB/media only.

This is an in-process HTTP transport test, not evidence of a working TCP server.
"""
import base64
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


def main():
    from alembic import command
    from alembic.config import Config
    from fastapi.testclient import TestClient
    from PIL import Image
    from sqlalchemy.orm import sessionmaker

    from app.core.config import settings
    from app.core.database import build_engine, get_db
    from app.main import create_app
    from app.modules.food.import_catalog import import_catalog
    from app.modules.food.models import CanteenLocation, Shop

    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="v2-render-", dir=cache) as temporary:
        directory = Path(temporary).resolve()
        assert directory.parent == cache.resolve()
        path = directory / "synthetic.db"
        config = Config(str(ROOT / "backend/alembic.ini"))
        config.set_main_option("script_location", str(ROOT / "backend/migrations"))
        config.set_main_option("sqlalchemy.url", "sqlite:///" + path.as_posix())
        command.upgrade(config, "head")
        import_catalog(path, json.loads((ROOT / "docs/data/demo-catalog.json").read_text()))
        photo = directory / "synthetic-avatar.png"
        Image.new("RGB", (160, 120), "#d8c8ed").save(photo)
        settings.media_directory = str(directory / "private_media")
        settings.cors_origins = ["http://127.0.0.1:8766"]
        settings.together_gps_enabled = os.environ.get("BITE_DORM_TESTING") != "1"
        engine = build_engine("sqlite:///" + path.as_posix())
        factory = sessionmaker(bind=engine, expire_on_commit=False)
        with factory() as db:
            for i in (900001, 900002):
                db.add(CanteenLocation(canteen_id=i, latitude=24.8,
                    longitude=120.9 if i == 900001 else 120.91, radius_m=100,
                    source="Synthetic browser fixture; not a real campus GPS location"))
                db.add(Shop(id=i, canteen_id=900001,
                    name=f"[DEMO] Test shop {i - 900000}",
                    source="Synthetic browser fixture", is_demo=True))
            db.commit()
        app = create_app(engine)

        def test_db():
            with factory() as db:
                yield db

        app.dependency_overrides[get_db] = test_db
        try:
            with TestClient(app, raise_server_exceptions=False) as client:
                print(json.dumps({"ready": True, "photo": str(photo)}), flush=True)
                for line in sys.stdin:
                    request = json.loads(line)
                    response = client.request(request["method"], request["path"],
                        headers=request.get("headers"),
                        content=base64.b64decode(request.get("body", "")))
                    print(json.dumps({"id": request["id"], "status": response.status_code,
                        "headers": dict(response.headers),
                        "body": base64.b64encode(response.content).decode()}), flush=True)
        finally:
            app.dependency_overrides.clear()
            engine.dispose()


if __name__ == "__main__":
    main()
