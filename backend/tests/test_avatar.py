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


def test_public_avatar_reader_cannot_mutate_owner_avatar(client, headers, photo):
    path = upload(client, headers, photo)
    account = client.post("/api/v1/auth/register", json={
        "username": "other.avatar", "display_name": "Other",
        "password": "disposable-other-password",
    }).json()
    other = {"Authorization": "Bearer " + account["access_token"]}
    assert client.get("/api/v1" + path).status_code == 401
    assert client.get("/api/v1" + path, headers=other).status_code == 200
    assert client.delete(AVATAR, headers=other).status_code == 200
    assert client.get("/api/v1" + path, headers=headers).status_code == 200


@pytest.fixture
def reader(client):
    response = client.post("/api/v1/auth/register", json={
        "username": "avatar.reader", "password": "synthetic-reader-password",
    })
    assert response.status_code == 201
    data = response.json()
    return {"Authorization": "Bearer " + data["access_token"]}, data["user"]["id"]


def test_avatar_metadata_in_people_posts_comments_and_follow_lists(
    client, headers, account, photo, reader,
):
    path = upload(client, headers, photo)
    other, _ = reader
    owner = account["user"]["id"]
    person = "/api/v1/social/people/" + owner
    assert client.get(person, headers=other).json()["avatar_path"] == path
    search = client.get("/api/v1/social/search", headers=other,
                        params={"q": account["user"]["username"]}).json()
    assert next(p for p in search if p["user_id"] == owner)["avatar_path"] == path
    assert client.post("/api/v1/social/follows/" + owner, headers=other).status_code == 200
    following = client.get("/api/v1/social/connections?group=following", headers=other).json()
    assert following[0]["avatar_path"] == path
    post = client.post("/api/v1/social/posts", headers=headers, json={
        "purpose": "question", "caption": "Which noodles?", "visibility": "public",
    })
    assert post.status_code == 201
    identifier = post.json()["id"]
    feed = client.get("/api/v1/social/posts?scope=community", headers=other).json()
    assert next(p for p in feed if p["id"] == identifier)["author_avatar_path"] == path
    comment = client.post(f"/api/v1/social/posts/{identifier}/comments", headers=headers,
                          json={"text": "I like soup noodles."})
    assert comment.status_code == 201
    comments = client.get(f"/api/v1/social/posts/{identifier}/comments", headers=other).json()
    assert comments[0]["author_avatar_path"] == path
    detail = client.get(f"/api/v1/social/posts/{identifier}/comments/{comment.json()['id']}",
                        headers=other)
    assert detail.json()["author_avatar_path"] == path


def test_private_avatar_requires_approved_follow_and_revokes_cached_url(
    client, headers, account, photo, reader,
):
    path = upload(client, headers, photo)
    other, reader_id = reader
    owner = account["user"]["id"]
    assert client.put("/api/v1/social/privacy", headers=headers,
                      json={"is_private": True}).status_code == 200
    person = "/api/v1/social/people/" + owner
    assert client.get(person, headers=other).json()["avatar_path"] is None
    assert client.get("/api/v1" + path, headers=other).status_code == 404
    follow = "/api/v1/social/follows/" + owner
    assert client.post(follow, headers=other).json()["requested"]
    assert client.get("/api/v1" + path, headers=other).status_code == 404
    accepted = client.post(f"/api/v1/social/follow-requests/{reader_id}/accept", headers=headers)
    assert accepted.status_code == 200
    assert client.get(person, headers=other).json()["avatar_path"] == path
    assert client.get("/api/v1" + path, headers=other).status_code == 200
    assert client.delete(follow, headers=other).status_code == 204
    assert client.get(person, headers=other).json()["avatar_path"] is None
    assert client.get("/api/v1" + path, headers=other).status_code == 404


@pytest.mark.parametrize("action", ["blocks", "restrictions"])
@pytest.mark.parametrize("initiated_by_owner", [True, False])
def test_block_or_hide_denies_both_cached_avatar_reads(
    client, headers, account, photo, reader, action, initiated_by_owner,
):
    path = upload(client, headers, photo)
    other, reader_id = reader
    other_path = upload(client, other, photo)
    owner = account["user"]["id"]
    assert client.get("/api/v1" + path, headers=other).status_code == 200
    actor, target = (headers, reader_id) if initiated_by_owner else (other, owner)
    result = client.post(f"/api/v1/social/{action}/{target}", headers=actor)
    assert result.status_code in (200, 204)
    assert client.get("/api/v1" + path, headers=other).status_code == 404
    assert client.get("/api/v1" + other_path, headers=headers).status_code == 404
    assert client.get("/api/v1" + path, headers=headers).status_code == 200
    if action == "restrictions" and initiated_by_owner:
        shell = client.get("/api/v1/social/people/" + reader_id, headers=headers)
        assert shell.status_code == 200
        assert shell.json()["avatar_path"] is None
        assert client.post("/api/v1/social/reconnections/" + reader_id,
                           headers=headers).status_code == 200
        assert client.get("/api/v1" + path, headers=other).status_code == 404


def test_avatar_reader_gets_current_version_and_null_after_removal(
    client, headers, account, photo, reader,
):
    other, _ = reader
    old = upload(client, headers, photo)
    current = upload(client, headers, photo)
    person = "/api/v1/social/people/" + account["user"]["id"]
    assert client.get(person, headers=other).json()["avatar_path"] == current
    assert client.get("/api/v1" + old, headers=other).status_code == 404
    assert client.delete(AVATAR, headers=headers).status_code == 200
    assert client.get(person, headers=other).json()["avatar_path"] is None
    assert client.get("/api/v1" + current, headers=other).status_code == 404


def test_active_match_does_not_grant_private_avatar_access(
    client, headers, account, photo, reader, session_factory,
):
    from v2_support import CANTEEN_ID, seed_canteen

    seed_canteen(session_factory)
    path = upload(client, headers, photo)
    other, _ = reader
    owner = account["user"]["id"]
    body = {"age": 22, "gender": "woman", "preferred_gender": "any",
            "preferences": {"canteen_ids": [CANTEEN_ID]}, "photo_base64": photo}
    for auth in (headers, other):
        assert client.put("/api/v1/together/matching/profile", headers=auth,
                          json=body).status_code == 200
    for auth in (headers, other):
        assert client.put("/api/v1/together/matching/discovery", headers=auth,
                          json={"enabled": True}).status_code == 200
    for auth, target in ((headers, reader[1]), (other, owner)):
        matched = client.post("/api/v1/together/matching/swipes", headers=auth,
                              json={"target_id": target, "decision": "like",
                                    "client_key": "avatar-mutual-like"})
    assert matched.json()["status"] == "matched"
    conversation = "/api/v1/together/conversations/" + matched.json()["conversation_id"]
    data = client.get(conversation, headers=other).json()
    assert next(m for m in data["members"] if m["user_id"] == owner)["avatar_path"] == path
    client.put("/api/v1/social/privacy", headers=headers, json={"is_private": True})
    data = client.get(conversation, headers=other).json()
    assert next(m for m in data["members"] if m["user_id"] == owner)["avatar_path"] is None
    assert client.get("/api/v1" + path, headers=other).status_code == 404
    assert client.get("/api/v1" + data["matching_card"]["photo_path"],
                      headers=other).status_code == 200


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
