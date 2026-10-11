import base64
import io
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest
from PIL import Image
from sqlalchemy.orm import Session

from app.core.config import settings

AVATAR = "/api/v1/auth/me/avatar"


@pytest.fixture(autouse=True)
def media(tmp_path, monkeypatch):
    path = tmp_path / "media"
    monkeypatch.setattr(settings, "media_directory", str(path))
    return path


@pytest.fixture
def photo():
    output = io.BytesIO()
    image = Image.new("RGB", (120, 80), "green")
    exif = Image.Exif()
    exif[270] = "private image metadata"
    image.save(output, format="JPEG", exif=exif)
    return base64.b64encode(output.getvalue()).decode()


def upload(client, headers, photo):
    response = client.post(AVATAR, headers=headers, json={"image_base64": photo})
    assert response.status_code == 200, response.text
    return response.json()["avatar_path"]


def test_avatar_missing_auth_and_extra_identity(client, headers, photo, media):
    assert client.get("/api/v1/auth/me", headers=headers).json()["avatar_path"] is None
    assert client.post(AVATAR, json={"image_base64": photo}).status_code == 401
    assert client.delete(AVATAR).status_code == 401
    assert client.post(AVATAR, headers=headers,
                       json={"image_base64": photo, "user_id": "forged"}).status_code == 422
    assert not media.exists()


def test_avatar_persistence_metadata_replacement_and_idempotent_removal(
    client, headers, photo, media,
):
    original = upload(client, headers, photo)
    assert client.get("/api/v1/auth/me", headers=headers).json()["avatar_path"] == original
    response = client.get("/api/v1" + original, headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert response.headers["cache-control"] == "no-store"
    with Image.open(io.BytesIO(response.content)) as image:
        assert image.size == (120, 80)
        assert len(image.getexif()) == 0
    changed = upload(client, headers, photo)
    assert changed != original
    assert client.get("/api/v1" + original, headers=headers).status_code == 404
    assert len(list(media.glob("*.jpg"))) == 1
    for _ in range(2):
        response = client.delete(AVATAR, headers=headers)
        assert response.status_code == 200
        assert response.json()["avatar_path"] is None
    assert list(media.glob("*.jpg")) == []
    assert client.get("/api/v1" + changed, headers=headers).status_code == 404


def test_other_account_cannot_read_or_mutate_owner_avatar(client, headers, photo):
    path = upload(client, headers, photo)
    account = client.post("/api/v1/auth/register", json={
        "email": "other-avatar@example.com", "display_name": "Other",
        "password": "disposable-other-password",
    }).json()
    other = {"Authorization": "Bearer " + account["access_token"]}
    assert client.get("/api/v1" + path).status_code == 401
    assert client.get("/api/v1" + path, headers=other).status_code == 404
    assert client.delete(AVATAR, headers=other).status_code == 200
    assert client.get("/api/v1" + path, headers=headers).status_code == 200


def test_missing_avatar_file_returns_safe_404(client, headers, photo, media):
    path = upload(client, headers, photo)
    for file in media.glob("*.jpg"):
        file.unlink()
    assert client.get("/api/v1" + path, headers=headers).status_code == 404


def test_failed_upload_keeps_previous_avatar_and_media(client, headers, photo, media):
    original = upload(client, headers, photo)
    assert client.post(AVATAR, headers=headers, json={"image_base64": "invalid"}).status_code == 422
    with patch.object(Session, "commit", side_effect=RuntimeError("commit failed")):
        with pytest.raises(RuntimeError, match="commit failed"):
            client.post(AVATAR, headers=headers, json={"image_base64": photo})
    assert client.get("/api/v1/auth/me", headers=headers).json()["avatar_path"] == original
    assert client.get("/api/v1" + original, headers=headers).status_code == 200
    assert len(list(media.glob("*.jpg"))) == 1


def test_concurrent_avatar_replacements_leave_one_current_file(client, headers, photo, media):
    upload(client, headers, photo)
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: client.post(
            AVATAR, headers=headers, json={"image_base64": photo},
        ), range(2)))
    assert all(response.status_code == 200 for response in responses)
    current = client.get("/api/v1/auth/me", headers=headers).json()["avatar_path"]
    assert client.get("/api/v1" + current, headers=headers).status_code == 200
    assert len(list(media.glob("*.jpg"))) == 1
