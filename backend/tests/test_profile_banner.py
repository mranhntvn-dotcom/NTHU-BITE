"""Actual banner normalization, owner revisions, protected versions and totals."""

import base64
import io
import subprocess

import imageio_ffmpeg
import pytest
from PIL import Image

from app.core.config import settings


def encoded_photo(animated=False):
    data = io.BytesIO()
    image = Image.new("RGB", (48, 32), "orange")
    if animated:
        image.save(
            data,
            "GIF",
            save_all=True,
            append_images=[Image.new("RGB", (48, 32), "blue")],
            duration=200,
            loop=0,
            comment=b"private metadata",
        )
    else:
        image.save(data, "PNG")
    return base64.b64encode(data.getvalue()).decode()


def other(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"username": "bannerviewer", "password": "synthetic-banner-password"},
    ).json()
    return r["user"]["id"], {"Authorization": "Bearer " + r["access_token"]}


def test_banner_focus_defaults_to_center(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    assert client.get("/api/v1/club/banner", headers=headers).json()["focus_y"] == 50
    saved = client.put(
        "/api/v1/club/banner", headers=headers,
        json={"data_base64": encoded_photo(), "revision": 0},
    )
    assert saved.status_code == 200, saved.text
    assert saved.json()["focus_y"] == 50


@pytest.mark.parametrize("animated", [False, True])
def test_banner_focus_save_patch_and_conflict(
    client, headers, account, tmp_path, monkeypatch, animated
):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    saved = client.put(
        "/api/v1/club/banner", headers=headers,
        json={"data_base64": encoded_photo(animated), "revision": 0, "focus_y": 20},
    )
    assert saved.status_code == 200, saved.text
    banner = saved.json()
    assert banner["focus_y"] == 20
    media_dir = tmp_path / "media" / "banners"
    files = {p.name: p.read_bytes() for p in media_dir.iterdir()}
    url = "/api/v1" + banner["media_path"]
    media_bytes = client.get(url, headers=headers).content
    _, guest = other(client)
    endpoint = "/api/v1/club/banner/focus"
    assert client.patch(endpoint, json={"focus_y": 80, "revision": 1}).status_code == 401
    assert client.patch(
        endpoint, headers=guest, json={"focus_y": 80, "revision": 0}
    ).status_code == 404
    patched = client.patch(endpoint, headers=headers, json={"focus_y": 80, "revision": 1})
    assert patched.status_code == 200, patched.text
    assert patched.json() == {**banner, "focus_y": 80, "revision": 2}
    assert {p.name: p.read_bytes() for p in media_dir.iterdir()} == files
    assert client.get(url, headers=headers).content == media_bytes
    visible = client.get(
        "/api/v1/club/profiles/" + account["user"]["id"] + "/banner", headers=guest
    )
    assert visible.json()["focus_y"] == 80
    assert client.patch(
        endpoint, headers=headers, json={"focus_y": 0, "revision": 1}
    ).status_code == 409
    assert client.get("/api/v1/club/banner", headers=headers).json()["focus_y"] == 80
    # Boundary positions are valid, and replacing/removing still rejects stale revisions.
    for focus, revision in ((0, 2), (100, 3)):
        response = client.patch(
            endpoint, headers=headers, json={"focus_y": focus, "revision": revision}
        )
        assert response.status_code == 200, response.text
        assert response.json()["focus_y"] == focus
    assert client.put(
        "/api/v1/club/banner", headers=headers,
        json={"data_base64": encoded_photo(), "revision": 1},
    ).status_code == 409
    removed = client.delete("/api/v1/club/banner?revision=4", headers=headers)
    assert removed.status_code == 200, removed.text
    assert removed.json()["focus_y"] == 50
    assert client.patch(
        endpoint, headers=headers, json={"focus_y": 10, "revision": 4}
    ).status_code == 409
    assert client.patch(
        endpoint, headers=headers, json={"focus_y": 10, "revision": 5}
    ).status_code == 404


@pytest.mark.parametrize("focus", [-1, 101, 1.5, 50.0, "40", True, None])
def test_banner_focus_rejects_invalid_values(client, headers, focus):
    body = {"focus_y": focus, "revision": 0}
    assert client.put(
        "/api/v1/club/banner", headers=headers,
        json={**body, "data_base64": encoded_photo()},
    ).status_code == 422
    assert client.patch("/api/v1/club/banner/focus", headers=headers, json=body).status_code == 422


@pytest.mark.parametrize("body", [
    {"revision": 0}, {"focus_y": 50}, {"focus_y": 50, "revision": -1},
    {"focus_y": 50, "revision": "0"}, {"focus_y": 50, "revision": 0, "user_id": "other"},
])
def test_banner_focus_requires_strict_owner_input(client, headers, body):
    assert client.patch("/api/v1/club/banner/focus", headers=headers, json=body).status_code == 422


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


def test_static_banner_revision_access_cleanup_and_remove(
    client, headers, account, session_factory, tmp_path, monkeypatch
):
    from app.modules.auth.models import User

    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    assert client.get("/api/v1/club/banner").status_code == 401
    assert client.get("/api/v1/club/banner", headers=headers).json()["kind"] == "none"
    _, guest = other(client)
    payload = {"data_base64": encoded_photo(), "revision": 0}
    saved = client.put("/api/v1/club/banner", headers=headers, json=payload)
    assert saved.status_code == 200, saved.text
    first = saved.json()
    assert first["kind"] == "image" and first["revision"] == 1
    url = "/api/v1" + first["media_path"]
    assert client.get(url, headers=guest).headers["content-type"] == "image/jpeg"
    assert client.get(url).status_code == 401
    assert client.put("/api/v1/club/banner", headers=headers, json=payload).status_code == 409
    assert len(list((tmp_path / "media" / "banners").iterdir())) == 1
    with session_factory() as db:
        db.get(User, account["user"]["id"]).is_private = True
        db.commit()
    assert client.get(url, headers=guest).status_code == 404
    assert (
        client.get(
            "/api/v1/club/profiles/" + account["user"]["id"] + "/banner", headers=guest
        ).status_code
        == 404
    )
    assert client.get(url, headers=headers).status_code == 200
    assert (
        client.put(
            "/api/v1/club/banner", headers=guest, json={**payload, "user_id": account["user"]["id"]}
        ).status_code
        == 422
    )
    second = client.put(
        "/api/v1/club/banner", headers=headers, json={**payload, "revision": 1}
    ).json()
    assert second["revision"] == 2
    assert client.get(url, headers=headers).status_code == 404
    assert client.delete("/api/v1/club/banner?revision=1", headers=headers).status_code == 409
    removed = client.delete("/api/v1/club/banner?revision=2", headers=headers)
    assert removed.status_code == 200 and removed.json()["kind"] == "none"
    assert removed.json()["revision"] == 3
    assert list((tmp_path / "media" / "banners").iterdir()) == []
    assert client.get("/api/v1" + second["poster_path"], headers=headers).status_code == 404


def test_gif_and_mp4_become_muted_h264_with_poster(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    from pathlib import Path

    original_replace = Path.replace

    def reject_cross_device_rename(source, target):
        if source.parent.name.startswith("bite-banner-"):
            raise OSError(18, "Invalid cross-device link")
        return original_replace(source, target)

    monkeypatch.setattr(Path, "replace", reject_cross_device_rename)
    gif = client.put(
        "/api/v1/club/banner",
        headers=headers,
        json={"data_base64": encoded_photo(True), "revision": 0},
    )
    assert gif.status_code == 200, gif.text
    assert gif.json()["kind"] == "video" and gif.json()["duration_ms"] == 400
    assert (
        client.get("/api/v1" + gif.json()["poster_path"], headers=headers).headers["content-type"]
        == "image/jpeg"
    )
    source = tmp_path / "with-audio.mp4"
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg,
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=red:size=32x32:duration=0.4",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=0.4",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            "-metadata",
            "title=private metadata",
            "-shortest",
            "-y",
            str(source),
        ],
        check=True,
    )
    video = client.put(
        "/api/v1/club/banner",
        headers=headers,
        json={"data_base64": base64.b64encode(source.read_bytes()).decode(), "revision": 1},
    )
    assert video.status_code == 200, video.text
    content = client.get("/api/v1" + video.json()["media_path"], headers=headers)
    assert content.headers["content-type"] == "video/mp4"
    normalized = tmp_path / "normalized.mp4"
    normalized.write_bytes(content.content)
    probe = subprocess.run([ffmpeg, "-hide_banner", "-i", str(normalized)], capture_output=True)
    diagnostic = probe.stderr.decode()
    assert (
        "h264" in diagnostic and "Audio:" not in diagnostic and "private metadata" not in diagnostic
    )
    assert len(list((tmp_path / "media" / "banners").iterdir())) == 2


def test_banner_rejects_invalid_and_long_animation(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    for raw in [b"not an image", b"GIF89a broken", b"\x00\x00\x00\x20ftyp broken"]:
        r = client.put(
            "/api/v1/club/banner",
            headers=headers,
            json={"data_base64": base64.b64encode(raw).decode(), "revision": 0},
        )
        assert r.status_code == 422
    data = io.BytesIO()
    Image.new("RGB", (32, 32)).save(data, "GIF", duration=20000)
    assert (
        client.put(
            "/api/v1/club/banner",
            headers=headers,
            json={"data_base64": base64.b64encode(data.getvalue()).decode(), "revision": 0},
        ).status_code
        == 422
    )
    assert client.get("/api/v1/club/banner", headers=headers).json()["revision"] == 0
    assert not (tmp_path / "media" / "banners").exists()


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
