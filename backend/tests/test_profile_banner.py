"""Retired banner routes preserve history and canonical social totals."""

from uuid import uuid4

import pytest

from app.core.config import settings
from app.modules.club.presentation import ProfileBanner


def other(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"username": "bannerviewer", "password": "synthetic-banner-password"},
    ).json()
    return r["user"]["id"], {"Authorization": "Bearer " + r["access_token"]}


@pytest.mark.parametrize("method,path", [
    ("GET", "/club/banner"), ("PUT", "/club/banner"),
    ("PATCH", "/club/banner/focus"), ("DELETE", "/club/banner"),
    ("GET", "/club/profiles/{owner}/banner"),
    ("GET", "/club/banners/{version}/media"), ("GET", "/club/banners/{version}/poster"),
])
def test_retired_banner_preserves_history(
    client, headers, account, session_factory, tmp_path, monkeypatch, method, path
):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path))
    owner, version = account["user"]["id"], str(uuid4())
    key = "a" * 32 + ".jpg"
    directory = tmp_path / "banners"
    directory.mkdir()
    stored = directory / key
    stored.write_bytes(b"private historical banner")
    with session_factory() as db:
        db.add(ProfileBanner(user_id=owner, version=version, kind="image", media_key=key,
                             poster_key=key, revision=7, updated_at=123, focus_y=20))
        db.commit()
    response = client.request(method, "/api/v1" + path.format(owner=owner, version=version),
                              headers=headers)
    assert response.status_code == 410, response.text
    assert response.json()["error"]["message"]
    assert stored.read_bytes() == b"private historical banner"
    with session_factory() as db:
        row = db.get(ProfileBanner, owner)
        assert (row.version, row.revision, row.focus_y, row.media_key) == (version, 7, 20, key)


def test_banner_focus_migration_preserves_existing_selection(tmp_path):
    from pathlib import Path

    from alembic import command
    from alembic.config import Config
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError
    from sqlalchemy.orm import Session

    from app.core.database import build_engine
    from app.modules.auth.models import User

    engine = build_engine(f"sqlite:///{tmp_path / 'focus-migration.db'}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    try:
        with engine.begin() as db:
            config.attributes["connection"] = db
            command.upgrade(config, "0016")
            # Use the real registration model defaults without publishing any media.
            with Session(bind=db) as session:
                session.add(User(
                    id="focus-owner", email="focus@example.invalid", created_at=123,
                    display_name="Synthetic owner", password_hash="synthetic",
                ))
                session.flush()
                session.commit()
            db.execute(text(
                "INSERT INTO profile_banners VALUES "
                "('focus-owner','saved-version','image','saved.jpg','saved.jpg',NULL,7,123)"
            ))
            before = db.execute(text("SELECT * FROM profile_banners")).one()
            command.upgrade(config, "head")
            after = db.execute(text("SELECT * FROM profile_banners")).one()
            assert tuple(after[:-1]) == tuple(before)
            assert after[-1] == 50
            for focus in (-1, 101):
                with pytest.raises(IntegrityError, match="CHECK"):
                    db.execute(text("UPDATE profile_banners SET focus_y=:focus"), {"focus": focus})
            for focus in (0, 100):
                db.execute(text("UPDATE profile_banners SET focus_y=:focus"), {"focus": focus})
            assert db.exec_driver_sql("PRAGMA foreign_key_check").all() == []
            with pytest.raises(RuntimeError, match="Forward-only"):
                command.downgrade(config, "0016")
    finally:
        engine.dispose()


def test_profile_counts_use_real_active_relationships_and_received_likes(
    client, headers, account, session_factory
):
    from app.modules.social.models import Block, Follow

    guest_id, guest = other(client)
    assert client.get("/api/v1/club/profile-summary", headers=headers).json() == {
        "followers": 0,
        "following": 0,
        "likes": 0,
    }
    with session_factory() as db:
        db.add(
            Follow(
                owner_id=guest_id, target_id=account["user"]["id"], status="active", created_at=1
            )
        )
        db.commit()
    post = client.post(
        "/api/v1/social/posts",
        headers=headers,
        json={"caption": "A synthetic food story", "purpose": "question", "visibility": "public"},
    ).json()
    assert (
        client.post("/api/v1/social/posts/" + post["id"] + "/like", headers=guest).status_code
        == 200
    )
    assert client.get("/api/v1/club/profile-summary", headers=headers).json() == {
        "followers": 1,
        "following": 0,
        "likes": 1,
    }
    with session_factory() as db:
        db.add(Block(owner_id=account["user"]["id"], target_id=guest_id))
        db.commit()
    assert client.get("/api/v1/club/profile-summary", headers=headers).json() == {
        "followers": 0,
        "following": 0,
        "likes": 0,
    }
