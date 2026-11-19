from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.core.database import build_engine, get_db
from app.core.rate_limit import auth_limiter
from app.main import create_app


@pytest.fixture(autouse=True)
def default_gps_mode(monkeypatch):
    # Local dorm configuration must not silently change unrelated API regressions.
    from app.core.config import settings
    monkeypatch.setattr(settings, "together_gps_enabled", True)


def migrate(engine):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")


@pytest.fixture
def db_engine(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    migrate(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(db_engine):
    return sessionmaker(bind=db_engine, expire_on_commit=False)


@pytest.fixture
def client(db_engine, session_factory):
    with auth_limiter.lock:
        auth_limiter.attempts.clear()
    app = create_app(db_engine)

    def test_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def account(client):
    result = client.post(
        "/api/v1/auth/register",
        json={
            "username": "synthetic",
            "display_name": "Synthetic student",
            "password": "synthetic-test-password",
        },
    )
    assert result.status_code == 201
    return result.json()


@pytest.fixture
def headers(account):
    return {"Authorization": f"Bearer {account['access_token']}"}
