import base64
import io
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from PIL import Image
from sqlalchemy import func, select

from app.core.config import settings
from app.modules.food.models import Canteen, CanteenLocation, Shop
from app.modules.together.locations import receipts
from app.modules.together.models import MealPhoto, StreakEvent

API = "/api/v1"


@pytest.fixture
def world(client, headers, session_factory, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    receipts.values.clear()
    people = [headers]
    for name in ("v2partner", "v2outsider"):
        response = client.post(
            API + "/auth/register", json={"username": name, "password": "synthetic-v2-password"}
        )
        assert response.status_code == 201, response.text
        people.append({"Authorization": "Bearer " + response.json()["access_token"]})
    identifiers = [client.get(API + "/auth/me", headers=h).json()["id"] for h in people]
    code = client.get(API + "/social/friend-code", headers=people[1]).json()["code"]
    request = client.post(API + "/social/friends", headers=headers, json={"code": code})
    assert request.status_code == 201
    assert (
        client.post(API + "/social/follows/" + identifiers[0], headers=people[1]).status_code == 200
    )
    assert (
        client.post(
            API + "/social/friends/" + identifiers[0] + "/accept", headers=people[1]
        ).status_code
        == 200
    )
    with session_factory() as db:
        for i in (1, 2):
            db.add(
                Canteen(
                    id=i,
                    name=f"[DEMO] Venue {i}",
                    area="Synthetic",
                    description="Synthetic GPS test fixture",
                    source="test fixture",
                    is_demo=True,
                )
            )
        db.flush()
        for i in (1, 2):
            db.add(
                CanteenLocation(
                    canteen_id=i,
                    latitude=24.0 + i / 100,
                    longitude=121,
                    radius_m=100,
                    source="synthetic test coordinates",
                )
            )
            db.add(
                Shop(
                    id=i, canteen_id=1, name=f"[DEMO] Shop {i}", source="test fixture", is_demo=True
                )
            )
        db.commit()
    stream = io.BytesIO()
    Image.new("RGB", (80, 100), "orange").save(stream, "JPEG")
    yield people, identifiers, base64.b64encode(stream.getvalue()).decode()
    receipts.values.clear()


def post(client, auth, body):
    response = client.post(API + "/social/posts", headers=auth, json=body)
    assert response.status_code == 201, response.text
    return response.json()


def ticket(client, auth, purpose="blog", session_id=None):
    body = {"purpose": purpose}
    if session_id:
        body["session_id"] = session_id
    response = client.post(API + "/capture/tickets", headers=auth, json=body)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def meal(client, world):
    people, ids, _ = world
    response = client.post(
        API + "/together/sessions", headers=people[0], json={"friend_id": ids[1], "canteen_id": 1}
    )
    assert response.status_code == 201, response.text
    path = API + "/together/sessions/" + response.json()["id"]
    assert client.post(path + "/accept", headers=people[1]).status_code == 200
    return path


def gps(client, path, auth, latitude=24.01):
    return client.post(
        path + "/confirm",
        headers=auth,
        json={"method": "gps", "location": {"latitude": latitude, "longitude": 121, "accuracy": 5}},
    )


def upload(client, path, auth, image, token=None):
    token = token or ticket(client, auth, "together", path.rsplit("/", 1)[1])
    return client.post(
        path + "/photos", headers=auth, json={"capture_ticket": token, "image_base64": image}
    )


def test_purposes_camera_ratio_poll_change_vote_and_privacy(client, world):
    people, _, photo = world
    question = post(client, people[0], {"purpose": "question", "caption": "Where to eat?"})
    assert question["image_path"] is None
    assert client.get(API + "/social/posts/" + question["id"], headers=people[2]).status_code == 404
    assert (
        client.post(
            API + "/social/posts",
            headers=people[0],
            json={"purpose": "blog", "caption": "Lunch", "image_base64": photo},
        ).status_code
        == 422
    )
    token = ticket(client, people[0])
    body = {
        "purpose": "blog",
        "caption": "Lunch",
        "capture_ticket": token,
        "image_base64": photo,
        "visibility": "friends",
    }
    blog = post(client, people[0], body)
    assert post(client, people[0], body)["id"] == blog["id"]
    media = client.get(API + blog["image_path"], headers=people[1])
    image = Image.open(io.BytesIO(media.content))
    assert image.width / image.height == 4 / 5 and not image.getexif()
    assert client.post(API + "/social/posts", headers=people[1], json=body).status_code == 422
    poll = post(
        client,
        people[0],
        {
            "purpose": "poll",
            "caption": "Pick lunch",
            "visibility": "public",
            "poll_options": ["Rice", "Noodles"],
        },
    )
    assert poll["poll"]["total_votes"] is None
    assert all(o["votes"] is None for o in poll["poll"]["options"])
    url = API + "/social/posts/" + poll["id"] + "/vote"
    options = poll["poll"]["options"]
    for index in (0, 0, 1):
        response = client.post(url, headers=people[1], json={"option_id": options[index]["id"]})
        assert response.status_code == 200, response.text
    assert response.json()["poll"]["total_votes"] == 1
    assert [o["votes"] for o in response.json()["poll"]["options"]] == [0, 1]
    hidden = client.get(API + "/social/posts/" + poll["id"], headers=people[2]).json()
    assert hidden["poll"]["total_votes"] is None


def test_notifications_read_isolation_snapshot_block_and_interactions(client, world):
    people, ids, _ = world
    item = post(
        client, people[0], {"purpose": "question", "caption": "Lunch?", "visibility": "friends"}
    )
    path = API + "/social/posts/" + item["id"]
    before = client.get(API + "/notifications/summary", headers=people[0]).json()
    for _ in range(2):
        result = client.post(path + "/like", headers=people[1])
        assert result.json()["likes_count"] == 1
    summary = client.get(API + "/notifications/summary", headers=people[0]).json()
    assert summary["total"] == before["total"] + 1
    comment = client.post(path + "/comments", headers=people[1], json={"text": "Try rice"})
    assert comment.status_code == 201, comment.text
    changed = client.get(API + "/notifications/summary", headers=people[0]).json()
    assert changed["total"] == summary["total"] + 1
    rows = client.get(API + "/notifications", headers=people[0]).json()["items"]
    outsider = client.post(
        API + "/notifications/read", headers=people[2], json={"ids": [r["id"] for r in rows]}
    )
    assert outsider.json()["total"] == 0
    read = client.post(
        API + "/notifications/read-all", headers=people[0], json={"watermark": summary["watermark"]}
    )
    assert read.json()["total"] == 1  # New comment arrived after the snapshot.
    assert (
        client.delete(path + "/comments/" + comment.json()["id"], headers=people[0]).status_code
        == 404
    )
    assert client.get(path + "/comments", headers=people[2]).status_code == 404
    assert client.post(API + "/social/blocks/" + ids[1], headers=people[0]).status_code == 204
    assert client.get(API + "/notifications/summary", headers=people[0]).json()["total"] == 0
    assert client.post(path + "/like", headers=people[1]).status_code == 404
    assert client.delete(API + "/social/blocks/" + ids[1], headers=people[0]).status_code == 204
    assert client.get(API + "/notifications/summary", headers=people[0]).json()["total"] == 0


def test_venue_change_locks_at_first_valid_gps_and_needs_two_photos(client, world, session_factory):
    people, _, photo = world
    path = meal(client, world)
    proposed = client.post(
        path + "/venue-change", headers=people[0], json={"canteen_id": 2, "venue_version": 1}
    )
    assert proposed.status_code == 200, proposed.text
    change = proposed.json()["venue_change"]["id"]
    assert gps(client, path, people[0], latitude=25).status_code == 409
    assert not client.get(path, headers=people[0]).json()["venue_locked"]
    first = gps(client, path, people[0])
    assert first.json()["venue_locked"] and not first.json()["gps_ready"]
    assert (
        client.post(path + "/venue-change/" + change + "/accept", headers=people[1]).status_code
        == 409
    )
    assert (
        client.post(
            path + "/venue-change", headers=people[0], json={"canteen_id": 2, "venue_version": 1}
        ).status_code
        == 409
    )
    assert (
        client.post(path + "/confirm", headers=people[1], json={"method": "manual"}).status_code
        == 422
    )
    assert gps(client, path, people[1]).json()["gps_ready"]
    first_photo = upload(client, path, people[0], photo)
    assert first_photo.json()["status"] == "accepted"
    token = ticket(client, people[1], "together", path.rsplit("/", 1)[1])
    completed = upload(client, path, people[1], photo, token)
    assert completed.json()["status"] == "completed" and completed.json()["credited"]
    assert len(completed.json()["photos"]) == 2
    assert upload(client, path, people[1], photo, token).json()["id"] == completed.json()["id"]
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(StreakEvent)) == 1
    for p in completed.json()["photos"]:
        assert client.get(API + p["image_path"], headers=people[2]).status_code == 404
        data = client.get(API + p["image_path"], headers=people[0])
        image = Image.open(io.BytesIO(data.content))
        assert image.width == image.height
    for auth, shop in zip(people[:2], (1, 2), strict=True):
        result = client.post(path + "/shop", headers=auth, json={"shop_id": shop})
        assert result.status_code == 200, result.text
        assert client.post(path + "/shop", headers=auth, json={"shop_id": shop}).status_code == 200
        assert (
            client.post(path + "/shop", headers=auth, json={"shop_id": 3 - shop}).status_code == 409
        )
    assert len(client.get(path, headers=people[0]).json()["shops"]) == 2


def test_accept_venue_before_gps_replay_and_camera_ownership(client, world):
    people, _, photo = world
    path = meal(client, world)
    changed = client.post(
        path + "/venue-change", headers=people[0], json={"canteen_id": 2, "venue_version": 1}
    ).json()
    cid = changed["venue_change"]["id"]
    accept = path + "/venue-change/" + cid + "/accept"
    assert client.post(accept, headers=people[0]).status_code == 403
    assert client.post(accept, headers=people[1]).json()["canteen_id"] == 2
    assert client.post(accept, headers=people[1]).json()["venue_version"] == 2
    assert gps(client, path, people[0]).status_code == 409  # Old venue GPS is rejected.
    for auth in people[:2]:
        assert gps(client, path, auth, latitude=24.02).status_code == 200
    token = ticket(client, people[0], "together", path.rsplit("/", 1)[1])
    assert upload(client, path, people[1], photo, token).status_code == 422
    assert upload(client, path, people[0], photo, token).status_code == 200
    assert (
        client.post(path + "/memories", headers=people[0], json={"image_base64": photo}).status_code
        == 409
    )


def test_expired_gps_camera_and_upload_race(client, world, session_factory, monkeypatch):
    people, _, photo = world
    path = meal(client, world)
    for auth in people[:2]:
        gps(client, path, auth)
    token = ticket(client, people[0], "together", path.rsplit("/", 1)[1])
    now = int(time.time())
    with monkeypatch.context() as clock_patch:
        clock_patch.setattr("app.modules.capture.interface.time.time", lambda: now + 601)
        assert upload(client, path, people[0], photo, token).status_code == 409
    tokens = [ticket(client, auth, "together", path.rsplit("/", 1)[1]) for auth in people[:2]]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(
                lambda pair: upload(client, path, pair[0], photo, pair[1]),
                zip(people[:2], tokens, strict=True),
            )
        )
    assert all(r.status_code == 200 for r in results), [r.text for r in results]
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(MealPhoto)) == 2
        assert db.scalar(select(func.count()).select_from(StreakEvent)) == 1


def test_expired_pending_photo_can_be_retaken_without_extra_credit(client, world, monkeypatch):
    people, _, image = world
    path = meal(client, world)
    for auth in people[:2]:
        gps(client, path, auth)
    first = upload(client, path, people[0], image).json()["photos"][0]
    later = int(time.time()) + 601
    monkeypatch.setattr("app.modules.together.router.time.time", lambda: later)
    for auth in people[:2]:
        gps(client, path, auth)
    assert upload(client, path, people[1], image).json()["status"] == "accepted"
    result = upload(client, path, people[0], image)
    assert result.json()["status"] == "completed" and result.json()["credited"]
    assert len(result.json()["photos"]) == 2
    assert next(p for p in result.json()["photos"] if p["id"] == first["id"])["created_at"] == later


def test_historical_meal_and_album_remain_private_readonly(client, world, session_factory):
    import uuid

    from app.core.media import save_image
    from app.modules.together.models import Memory, TogetherSession

    people, ids, image = world
    identifier, memory_id = str(uuid.uuid4()), str(uuid.uuid4())
    key = save_image(image)
    with session_factory() as db:
        db.add(TogetherSession(id=identifier, inviter_id=ids[0], invitee_id=ids[1],
            pair_key=":".join(sorted(ids[:2])), status="completed", completed_at=int(time.time()),
            created_at=int(time.time()), verification="manual", policy_version=1))
        db.flush()
        db.add(Memory(id=memory_id, session_id=identifier, owner_id=ids[0],
            caption="Historical record", media_key=key, created_at=int(time.time())))
        db.add(StreakEvent(session_id=identifier, pair_key=":".join(sorted(ids[:2])),
            credited_at=int(time.time()), recovery=False))
        db.commit()
    path = API + "/together/sessions/" + identifier
    for auth in people[:2]:
        row = client.get(path, headers=auth).json()
        assert row["policy_version"] == 1 and row["verification"] == "manual"
        assert row["credited"] and row["photos"] == [] and row["canteen_id"] is None
        memories = client.get(path + "/memories", headers=auth).json()
        assert memories[0]["caption"] == "Historical record"
        assert client.get(API + memories[0]["image_path"], headers=auth).status_code == 200
        assert client.post(path + "/memories", headers=auth,
            json={"image_base64": image}).status_code == 409
    assert client.get(path, headers=people[2]).status_code == 404
    assert client.get(API + "/together/memories/" + memory_id + "/image",
        headers=people[2]).status_code == 404
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(StreakEvent)) == 1
