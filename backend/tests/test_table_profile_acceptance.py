"""Multi-account acceptance of Table races and canonical Profile permissions."""

import base64
import io
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from threading import Barrier
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
from PIL import Image
from sqlalchemy import func, select

from app.core.config import settings
from app.modules.food.models import Canteen, Dish
from app.modules.together import parties
from app.modules.together.party_models import Party, PartyAttendance


def register(client, username):
    response = client.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "synthetic-acceptance-password"},
    )
    assert response.status_code == 201, response.text
    result = response.json()
    return result["user"]["id"], {"Authorization": "Bearer " + result["access_token"]}


@pytest.fixture
def table_payload(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=701, name="[DEMO] Acceptance hall", area="Test", source="fixture"))
        db.commit()
    return {
        "title": "Acceptance lunch",
        "canteen_id": 701,
        "scheduled_at": int(time.time()) + 3600,
        "capacity": 2,
        "client_key": "acceptance-table-001",
    }


def create_table(client, headers, payload):
    response = client.post("/api/v1/together/parties", headers=headers, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def race(*operations):
    barrier = Barrier(len(operations))

    def start(operation):
        barrier.wait(timeout=10)
        return operation()

    with ThreadPoolExecutor(max_workers=len(operations)) as executor:
        return list(executor.map(start, operations))


def test_last_seat_has_one_winner_and_no_chat_access_for_loser(client, headers, table_payload):
    table = create_table(client, headers, table_payload)
    _, first = register(client, "seat_first")
    _, second = register(client, "seat_second")
    url = "/api/v1/together/parties/" + table["id"]
    results = race(
        lambda: client.post(url + "/join", headers=first),
        lambda: client.post(url + "/join", headers=second),
    )
    assert sorted(response.status_code for response in results) == [200, 409]
    chat_url = "/api/v1/together/conversations/" + table["conversation_id"]
    for guest, response in zip((first, second), results):
        winner = response.status_code == 200
        assert client.get(chat_url, headers=guest).status_code == (200 if winner else 404)
        if winner:
            assert client.post(url + "/join", headers=guest).json()["member_count"] == 2
            assert client.post(url + "/leave", headers=guest).status_code == 200
            assert client.get(chat_url, headers=guest).status_code == 404
            assert client.post(url + "/join", headers=guest).json()["member_count"] == 2
    assert client.get(url, headers=headers).json()["member_count"] == 2


def test_simultaneous_create_retry_creates_one_table(
    client, headers, table_payload, session_factory
):
    responses = race(
        lambda: client.post("/api/v1/together/parties", headers=headers, json=table_payload),
        lambda: client.post("/api/v1/together/parties", headers=headers, json=table_payload),
    )
    assert [response.status_code for response in responses] == [201, 201]
    assert responses[0].json()["id"] == responses[1].json()["id"]
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(Party)) == 1
    conflict = client.post(
        "/api/v1/together/parties", headers=headers,
        json={**table_payload, "title": "Changed retry"},
    )
    assert conflict.status_code == 409


def test_simultaneous_outfit_saves_preserve_one_revision(client, headers):
    responses = race(*(
        lambda palette=palette: client.put(
            "/api/v1/club/avatar", headers=headers,
            json={"palette": palette, "pose": "Wave", "revision": 0},
        )
        for palette in ("forest", "amber")
    ))
    assert sorted(response.status_code for response in responses) == [200, 409]
    winner = next(response.json() for response in responses if response.status_code == 200)
    assert winner["revision"] == 1
    assert client.get("/api/v1/club/avatar", headers=headers).json() == winner


def test_journal_and_activity_cannot_be_retargeted_to_another_account(
    client, headers, account, table_payload, session_factory
):
    with session_factory() as db:
        db.add(Dish(id=701, canteen_id=701, name="[DEMO] Private meal", price_twd=80,
                    diet="omnivore", source="fixture", is_demo=True))
        db.commit()
    meal = client.post(
        "/api/v1/club/meals", headers=headers,
        json={"client_key": "private-journal-001", "dish_id": 701,
              "meal_date": datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat(),
              "actual_spend_twd": 87},
    )
    assert meal.status_code == 201, meal.text
    assert client.get("/api/v1/club/stats", headers=headers).json()["meal_count"] == 1
    _, guest = register(client, "private_journal_guest")
    for key in ("user_id", "target", "owner_id"):
        params = {key: account["user"]["id"]}
        journal = client.get("/api/v1/club/meals", headers=guest, params=params)
        assert journal.status_code == 200 and journal.json()["items"] == []
        activity = client.get("/api/v1/club/stats", headers=guest, params=params)
        assert activity.status_code == 200
        assert activity.json()["meal_count"] == 0 and activity.json()["heatmap"] == []
    deletion = client.delete("/api/v1/club/meals/" + meal.json()["id"], headers=guest)
    assert deletion.status_code == 404
    assert len(client.get("/api/v1/club/meals", headers=headers).json()["items"]) == 1


@pytest.mark.parametrize(
    ("delta", "state", "status"),
    [(-1801, "not_open", 409), (-1800, "open", 200), (7200, "open", 200), (7201, "closed", 409)],
)
def test_attendance_boundaries_are_server_controlled(
    client, headers, table_payload, session_factory, monkeypatch, delta, state, status
):
    table = create_table(client, headers, table_payload)
    monkeypatch.setattr(
        parties, "time", SimpleNamespace(time=lambda: table_payload["scheduled_at"] + delta)
    )
    url = "/api/v1/together/parties/" + table["id"]
    assert client.get(url, headers=headers).json()["attendance_state"] == state
    assert client.post(url + "/check-in", headers=headers).status_code == status
    assert client.post(url + "/check-in", headers=headers).status_code == status
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(PartyAttendance)) == (status == 200)


def test_cancel_preserves_member_chat_and_history_but_stops_new_actions(
    client, headers, table_payload
):
    table = create_table(client, headers, table_payload)
    _, guest = register(client, "cancel_guest")
    _, outsider = register(client, "cancel_outsider")
    url = "/api/v1/together/parties/" + table["id"]
    assert client.post(url + "/join", headers=guest).status_code == 200
    assert client.post(url + "/cancel", headers=guest).status_code == 403
    assert client.post(url + "/cancel", headers=headers).status_code == 200
    assert client.post(url + "/join", headers=outsider).status_code == 409
    assert client.post(url + "/check-in", headers=guest).status_code == 409
    chat = "/api/v1/together/conversations/" + table["conversation_id"]
    assert client.get(chat, headers=guest).status_code == 200
    assert client.get(chat, headers=outsider).status_code == 404
    history = client.get(
        "/api/v1/together/parties?scope=mine&state=history", headers=guest
    ).json()
    assert [item["id"] for item in history["items"]] == [table["id"]]
    assert client.post(url + "/leave", headers=guest).status_code == 200
    assert client.get(chat, headers=guest).status_code == 404


@pytest.mark.parametrize("day", ["0001-01-01", "9999-12-31"])
def test_valid_extreme_calendar_filter_returns_empty_page(client, headers, day):
    response = client.get("/api/v1/together/parties", headers=headers, params={"date": day})
    assert response.status_code == 200, response.text
    assert response.json() == {"items": [], "next_offset": None}


@pytest.fixture
def profile_assets(client, headers, account, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "private-media"))
    output = io.BytesIO()
    Image.new("RGB", (48, 32), "green").save(output, "PNG")
    photo = base64.b64encode(output.getvalue()).decode()
    avatar = client.post("/api/v1/auth/me/avatar", headers=headers, json={"image_base64": photo})
    assert avatar.status_code == 200, avatar.text
    banner = client.put(
        "/api/v1/club/banner", headers=headers, json={"data_base64": photo, "revision": 0}
    )
    assert banner.status_code == 200, banner.text
    character = client.put(
        "/api/v1/club/avatar", headers=headers,
        json={"palette": "forest", "pose": "Wave", "revision": 0},
    )
    assert character.status_code == 200, character.text
    identifier = account["user"]["id"]
    return [
        "/api/v1" + avatar.json()["avatar_path"],
        "/api/v1" + banner.json()["media_path"],
        "/api/v1" + banner.json()["poster_path"],
        "/api/v1/club/profiles/" + identifier + "/banner",
        "/api/v1/club/avatars/" + identifier,
    ]


def test_private_profile_pending_approved_and_removed_follow(
    client, headers, account, profile_assets
):
    owner_id = account["user"]["id"]
    guest_id, guest = register(client, "private_guest")
    assert client.put("/api/v1/social/privacy", headers=headers,
                      json={"is_private": True}).status_code == 200

    def assert_access(status):
        for path in profile_assets:
            assert client.get(path, headers=guest).status_code == status, path

    assert_access(404)
    request = client.post("/api/v1/social/follows/" + owner_id, headers=guest)
    assert request.status_code == 200 and request.json()["requested"]
    assert_access(404)
    assert client.post("/api/v1/social/follow-requests/" + guest_id + "/accept",
                       headers=headers).status_code == 200
    assert_access(200)
    assert client.delete("/api/v1/social/followers/" + guest_id, headers=headers).status_code == 204
    assert_access(404)
    for path in profile_assets:
        assert client.get(path, headers=headers).status_code == 200


@pytest.mark.parametrize("policy", ["blocks", "restrictions"])
@pytest.mark.parametrize("guest_initiates", [False, True])
def test_either_direction_connection_denial_revokes_table_and_profile(
    client, headers, account, table_payload, profile_assets, policy, guest_initiates
):
    owner_id = account["user"]["id"]
    guest_id, guest = register(client, "denied_guest")
    table = create_table(client, headers, table_payload)
    table_url = "/api/v1/together/parties/" + table["id"]
    assert client.post(table_url + "/join", headers=guest).status_code == 200
    for path in profile_assets:
        assert client.get(path, headers=guest).status_code == 200
    actor, target = (guest, owner_id) if guest_initiates else (headers, guest_id)
    assert client.post("/api/v1/social/" + policy + "/" + target, headers=actor).status_code == 204
    for path in [*profile_assets, table_url, table_url + "/join"]:
        response = (client.post(path, headers=guest) if path.endswith("/join")
                    else client.get(path, headers=guest))
        assert response.status_code == 404, path
    assert client.get("/api/v1/together/parties", headers=guest).json()["items"] == []
    assert client.get("/api/v1/together/parties?scope=mine", headers=guest).json()["items"] == []
