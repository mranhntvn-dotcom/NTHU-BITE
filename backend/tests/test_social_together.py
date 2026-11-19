import base64
import io
import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from PIL import Image
from sqlalchemy import func, select
from v2_support import CANTEEN_ID, GPS, blog_body, finish_photos, seed_canteen

from app.core.config import settings
from app.core.image_policy import MAX_IMAGE_REQUEST_BYTES
from app.modules.together.locations import receipts
from app.modules.together.models import Streak, StreakEvent
from app.modules.together.policy import HOUR, continuity, decide_credit, taiwan_month

SOCIAL = "/api/v1/social/posts"
TOGETHER = "/api/v1/together"


@pytest.fixture(autouse=True)
def private_media(tmp_path, monkeypatch, session_factory):
    seed_canteen(session_factory)
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    receipts.values.clear()
    yield
    receipts.values.clear()


@pytest.fixture
def photo():
    stream = io.BytesIO()
    image = Image.new("RGB", (40, 30), "green")
    exif = Image.Exif()
    exif[270] = "private metadata"
    image.save(stream, format="JPEG", exif=exif)
    return base64.b64encode(stream.getvalue()).decode()


@pytest.fixture
def partner(client, headers):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "partner",
            "password": "synthetic-partner-password",
            "display_name": "Partner",
        },
    )
    assert response.status_code == 201
    auth = {"Authorization": "Bearer " + response.json()["access_token"]}
    code = client.get("/api/v1/social/friend-code", headers=auth).json()["code"]
    result = client.post("/api/v1/social/friends", headers=headers, json={"code": code})
    assert result.status_code == 201
    own_id = client.get("/api/v1/auth/me", headers=headers).json()["id"]
    assert client.post("/api/v1/social/follows/" + own_id, headers=auth).status_code == 200
    accepted = client.post("/api/v1/social/friends/" + own_id + "/accept", headers=auth)
    assert accepted.status_code == 200
    return auth


@pytest.fixture
def outsider(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "outsider",
            "password": "synthetic-outsider-password",
            "display_name": "Outsider",
        },
    )
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def person_id(client, headers):
    return client.get("/api/v1/auth/me", headers=headers).json()["id"]


def test_legacy_email_invite_preserves_friendship_and_identity(
    client,
    headers,
    partner,
    session_factory,
):
    from app.modules.auth.models import User

    identifier = person_id(client, partner)
    with session_factory() as db:
        db.get(User, identifier).email = "partner@example.com"
        db.commit()
    response = client.post(
        TOGETHER + "/sessions",
        headers=headers,
        json={"email": "PARTNER@example.com", "canteen_id": CANTEEN_ID},
    )
    assert response.status_code == 201
    assert response.json()["invitee_id"] == identifier


def invitation(client, headers, partner):
    response = client.post(
        TOGETHER + "/sessions",
        headers=headers,
        json={"friend_id": person_id(client, partner), "canteen_id": CANTEEN_ID},
    )
    assert response.status_code == 201, response.text
    identifier = response.json()["id"]
    assert (
        client.post(TOGETHER + f"/sessions/{identifier}/accept", headers=partner).status_code == 200
    )
    return identifier


def complete(client, headers, partner, recover=False):
    identifier = invitation(client, headers, partner)
    url = TOGETHER + f"/sessions/{identifier}"
    for auth in (headers, partner):
        response = client.post(
            url + "/confirm",
            headers=auth,
            json={"method": "gps", "location": GPS, "recover": recover},
        )
        assert response.status_code == 200, response.text
    return finish_photos(client, url, headers, partner)


def test_private_post_lifecycle_and_sanitized_media(client, headers, outsider, photo):
    response = client.post(
        SOCIAL, headers=headers, json=blog_body(client, headers, photo, caption=" Lunch ")
    )
    assert response.status_code == 201
    post = response.json()
    assert post["visibility"] == "private" and post["caption"] == "Lunch"
    path = "/api/v1" + post["image_path"]
    assert client.get(path).status_code == 401
    assert client.get(path, headers=outsider).status_code == 404
    assert client.get(SOCIAL, headers=outsider).json() == []
    result = client.get(path, headers=headers)
    assert result.headers["cache-control"] == "no-store"
    with Image.open(io.BytesIO(result.content)) as sanitized:
        assert sanitized.format == "JPEG" and not sanitized.getexif()
    assert client.delete(SOCIAL + "/" + post["id"], headers=outsider).status_code == 404
    assert client.delete(SOCIAL + "/" + post["id"], headers=headers).status_code == 204
    assert not list(__import__("pathlib").Path(settings.media_directory).iterdir())
    assert client.get(path, headers=headers).status_code == 404


@pytest.mark.parametrize("value", ["bad!", base64.b64encode(b"not an image").decode()])
def test_invalid_photo_creates_no_post(client, headers, value):
    assert (
        client.post(SOCIAL, headers=headers, json=blog_body(client, headers, value)).status_code
        == 422
    )
    assert client.get(SOCIAL, headers=headers).json() == []


def test_invalid_reference_cleans_media(client, headers, photo):
    assert (
        client.post(
            SOCIAL,
            headers=headers,
            json={
                **blog_body(client, headers, photo),
                "dish_id": 99999,
            },
        ).status_code
        == 422
    )
    assert not list(__import__("pathlib").Path(settings.media_directory).glob("*"))


def test_body_limit_and_cors_delete(client):
    result = client.post(
        SOCIAL, content=b"x" * (MAX_IMAGE_REQUEST_BYTES + 1),
        headers={"Origin": "http://localhost:8081"}
    )
    assert result.status_code == 413 and result.headers["cache-control"] == "no-store"
    assert result.headers["access-control-allow-origin"] == "http://localhost:8081"
    cors = client.options(
        SOCIAL + "/identifier",
        headers={
            "Origin": "http://localhost:8081",
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "authorization",
        },
    )
    assert cors.status_code == 200 and "DELETE" in cors.headers["access-control-allow-methods"]


def test_invite_accept_mutual_confirmation_idempotency(client, headers, partner, outsider):
    response = client.post(
        TOGETHER + "/sessions",
        headers=headers,
        json={"friend_id": person_id(client, partner), "canteen_id": CANTEEN_ID},
    )
    identifier = response.json()["id"]
    url = TOGETHER + f"/sessions/{identifier}"
    assert client.post(url + "/accept", headers=headers).status_code == 403
    assert (
        client.post(url + "/confirm", headers=headers, json={"method": "manual"}).status_code == 409
    )
    for action in ("accept", "cancel", "confirm"):
        assert (
            client.post(url + "/" + action, headers=outsider, json={"method": "manual"}).status_code
            == 404
        )
    assert client.post(url + "/accept", headers=partner).status_code == 200
    first = client.post(
        url + "/confirm", headers=headers, json={"method": "gps", "location": GPS}
    ).json()
    assert first["status"] == "accepted" and not first["credited"]
    for _ in range(2):
        retry = client.post(
            url + "/confirm", headers=headers, json={"method": "gps", "location": GPS}
        ).json()
        assert retry["status"] == "accepted"
    gps_result = client.post(
        url + "/confirm", headers=partner, json={"method": "gps", "location": GPS}
    ).json()
    assert gps_result["status"] == "accepted" and gps_result["gps_ready"]
    assert not gps_result["credited"]
    result = finish_photos(client, url, headers, partner)
    assert result["status"] == "completed" and result["verification"] == "gps"
    assert result["credited"]
    retry = client.post(
        url + "/confirm", headers=partner, json={"method": "gps", "location": GPS, "recover": True}
    ).json()
    assert retry == result
    assert client.post(url + "/cancel", headers=headers).status_code == 409
    assert client.get(TOGETHER + "/sessions", headers=outsider).json() == []
    assert client.get(TOGETHER + "/streaks", headers=outsider).json() == []
    assert client.get(TOGETHER + "/streaks", headers=headers).json()[0]["count"] == 1


def test_one_active_pair_even_after_accept_and_cancellation(client, headers, partner):
    identifier = invitation(client, headers, partner)
    assert (
        client.post(
            TOGETHER + "/sessions",
            headers=headers,
            json={"friend_id": person_id(client, partner), "canteen_id": CANTEEN_ID},
        ).status_code
        == 409
    )
    assert (
        client.post(
            TOGETHER + "/sessions",
            headers=partner,
            json={"friend_id": person_id(client, headers), "canteen_id": CANTEEN_ID},
        ).status_code
        == 409
    )
    assert (
        client.post(TOGETHER + f"/sessions/{identifier}/cancel", headers=partner).json()["status"]
        == "cancelled"
    )
    invitation(client, headers, partner)


def test_invitation_validation(client, headers, account):
    for body in (
        {"email": "synthetic@example.com"},
        {"email": "missing@example.com"},
        {"email": "partner@example.com", "inviter_id": "forged"},
    ):
        response = client.post(TOGETHER + "/sessions", headers=headers, json=body)
        assert response.status_code in (422, 404)


def test_concurrent_invites_and_confirmation_credit_once(client, headers, partner, session_factory):
    def invite():
        return client.post(
            TOGETHER + "/sessions",
            headers=headers,
            json={"friend_id": person_id(client, partner), "canteen_id": CANTEEN_ID},
        )

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(lambda _: invite(), range(4)))
    assert sorted(r.status_code for r in results) == [201, 409, 409, 409]
    identifier = next(r.json()["id"] for r in results if r.status_code == 201)
    url = TOGETHER + f"/sessions/{identifier}"
    client.post(url + "/accept", headers=partner)
    auths = [headers, partner] * 4
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(
            executor.map(
                lambda auth: client.post(
                    url + "/confirm",
                    headers=auth,
                    json={"method": "gps", "location": GPS},
                ),
                auths,
            )
        )
    assert all(r.status_code == 200 for r in results)
    finish_photos(client, url, headers, partner)
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(StreakEvent)) == 1
        assert db.scalar(select(Streak)).count == 1


def test_gps_bounds_freshness_and_no_manual_fallback(client, headers, partner, monkeypatch):
    identifier = invitation(client, headers, partner)
    path = TOGETHER + f"/sessions/{identifier}"
    url = path + "/confirm"
    now = int(time.time())
    monkeypatch.setattr("app.modules.together.router.time", SimpleNamespace(time=lambda: now))
    assert (
        client.post(url, headers=headers, json={"method": "gps", "location": GPS}).status_code
        == 200
    )
    now += 121
    stale = client.post(url, headers=partner, json={"method": "gps", "location": GPS})
    assert stale.status_code == 200 and not stale.json()["gps_ready"]
    refreshed = client.post(url, headers=headers, json={"method": "gps", "location": GPS})
    assert refreshed.json()["status"] == "accepted" and refreshed.json()["gps_ready"]
    assert not refreshed.json()["credited"]
    assert client.post(url, headers=partner, json={"method": "manual"}).status_code == 422
    too_far = {**GPS, "latitude": 25.0}
    assert (
        client.post(url, headers=partner, json={"method": "gps", "location": too_far}).status_code
        == 409
    )


@pytest.mark.parametrize(
    "body",
    [
        {"method": "gps"},
        {"method": "manual", "location": {"latitude": 0, "longitude": 0, "accuracy": 1}},
        {"method": "gps", "location": {"latitude": 91, "longitude": 0, "accuracy": 1}},
        {"method": "gps", "location": {"latitude": 24, "longitude": 120, "accuracy": 51}},
        {"method": "manual", "completed_at": 1},
        {"method": "manual", "recover": 1},
    ],
)
def test_confirmation_rejects_forgery(client, headers, partner, body):
    identifier = invitation(client, headers, partner)
    assert (
        client.post(
            TOGETHER + f"/sessions/{identifier}/confirm", headers=headers, json=body
        ).status_code
        == 422
    )


def test_meal_photos_are_two_only_and_participant_private(
    client, headers, partner, outsider, photo
):
    identifier = invitation(client, headers, partner)
    path = TOGETHER + f"/sessions/{identifier}"
    payload = {"caption": "Our lunch", "image_base64": photo}
    assert client.post(path + "/memories", headers=headers, json=payload).status_code == 409
    for auth in (headers, partner):
        client.post(path + "/confirm", headers=auth, json={"method": "gps", "location": GPS})
    completed = finish_photos(client, path, headers, partner, photo)
    assert len(completed["photos"]) == 2
    assert client.post(path + "/memories", headers=partner, json=payload).status_code == 409
    assert client.get(path + "/memories", headers=outsider).status_code == 404
    image_path = "/api/v1" + completed["photos"][0]["image_path"]
    assert client.get(image_path, headers=partner).status_code == 200
    assert client.get(image_path, headers=outsider).status_code == 404
    assert client.delete(image_path, headers=headers).status_code == 405


def test_credit_spacing_cap_and_recovery_in_real_transactions(
    client,
    headers,
    partner,
    session_factory,
    monkeypatch,
):
    # Noon Taiwan time; four completions on one local day, exactly three hours apart.
    now = 1_791_604_800
    monkeypatch.setattr("app.modules.together.router.time", SimpleNamespace(time=lambda: now))
    monkeypatch.setattr("app.modules.capture.router.time", SimpleNamespace(time=lambda: now))
    results = []
    for _ in range(4):
        results.append(complete(client, headers, partner))
        now += 3 * HOUR
    assert [r["credited"] for r in results] == [True, True, True, False]
    with session_factory() as db:
        streak = db.scalar(select(Streak))
        assert streak.count == 3
        last = streak.last_credit_at
    now = last + 72 * HOUR + 1
    recovered = complete(client, headers, partner, recover=True)
    assert recovered["recovered"]
    with session_factory() as db:
        assert db.scalar(select(Streak)).count == 4
    repeated = complete(client, headers, partner, recover=True)
    assert not repeated["credited"] and not repeated["recovered"]
    now += 120 * HOUR + 1
    restarted = complete(client, headers, partner, recover=True)
    assert restarted["credited"] and not restarted["recovered"]
    with session_factory() as db:
        assert db.scalar(select(Streak)).count == 1


@pytest.mark.parametrize(
    "gap,expected",
    [
        (72 * HOUR, "active"),
        (72 * HOUR + 1, "recoverable"),
        (120 * HOUR, "recoverable"),
        (120 * HOUR + 1, "expired"),
    ],
)
def test_exact_continuity_boundaries(gap, expected):
    assert continuity(1000, 1000 + gap) == expected


def test_credit_boundaries_and_taiwan_month_reset():
    now = 1_791_604_800
    assert not decide_credit(4, now - 3 * HOUR + 1, [], now).credited
    assert decide_credit(4, now - 3 * HOUR, [], now).count == 5
    events = [SimpleNamespace(credited_at=now - i * 3 * HOUR, recovery=False) for i in range(3)]
    assert not decide_credit(3, now - 3 * HOUR, events, now).credited
    uses = [SimpleNamespace(credited_at=now - i, recovery=True) for i in range(2)]
    assert not decide_credit(5, now - 73 * HOUR, uses, now, True).recovered
    previous_month = now - 35 * 24 * HOUR
    assert taiwan_month(previous_month) != taiwan_month(now)
    uses[0].credited_at = previous_month
    assert decide_credit(5, now - 73 * HOUR, uses, now, True).count == 6
