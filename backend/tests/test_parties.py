import time

import pytest

from app.modules.food.models import Canteen


def person(client, name):
    r = client.post(
        "/api/v1/auth/register",
        json={"username": name, "display_name": name, "password": "synthetic-password-123"},
    )
    assert r.status_code == 201
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.mark.parametrize("method", ["get", "post"])
def test_party_canteen_id_cannot_overflow_sqlite(client, headers, method):
    url = "/api/v1/together/parties"
    if method == "get":
        response = client.get(url, headers=headers, params={"canteen_id": 2**63})
    else:
        response = client.post(url, headers=headers, json={
            "title": "Lunch", "canteen_id": 2**63, "scheduled_at": int(time.time()) + 60,
            "client_key": "overflow-party-id",
        })
    assert response.status_code == 422


def test_party_capacity_retry_attendance_and_cancel(client, headers, session_factory):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Synthetic venue", area="Test", source="fixture", is_demo=True))
        db.commit()
    assert client.get("/api/v1/together/parties").status_code == 401
    payload = {
        "title": "Lunch club",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 60,
        "capacity": 2,
        "client_key": "party-test-001",
    }
    r = client.post("/api/v1/together/parties", headers=headers, json=payload)
    assert r.status_code == 201, r.text
    party = r.json()
    assert (
        client.post("/api/v1/together/parties", headers=headers, json=payload).json()["id"]
        == party["id"]
    )
    a, b = person(client, "partyguest"), person(client, "partyother")
    url = "/api/v1/together/parties/" + party["id"]
    assert client.post(url + "/check-in", headers=b).status_code == 404
    assert client.post(url + "/join", headers=a).status_code == 200
    assert client.post(url + "/join", headers=a).json()["member_count"] == 2
    assert client.post(url + "/join", headers=b).status_code == 409
    assert client.post(url + "/check-in", headers=a).json()["checked_in"] is True
    assert (
        client.get(
            "/api/v1/together/conversations/" + party["conversation_id"], headers=a
        ).status_code
        == 200
    )
    assert client.post(url + "/cancel", headers=a).status_code == 403
    assert client.post(url + "/leave", headers=a).status_code == 200
    assert (
        client.get(
            "/api/v1/together/conversations/" + party["conversation_id"], headers=a
        ).status_code
        == 404
    )
    assert client.post(url + "/cancel", headers=headers).json()["status"] == "cancelled"
    assert client.post(url + "/join", headers=b).status_code == 409


def test_party_validation_and_block_visibility(client, headers, session_factory, account):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Synthetic venue", area="Test", source="fixture", is_demo=True))
        db.commit()
    base = {
        "title": "Test",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 300,
        "capacity": 3,
        "client_key": "party-test-002",
    }
    assert (
        client.post(
            "/api/v1/together/parties", headers=headers, json={**base, "capacity": 6}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/together/parties", headers=headers, json={**base, "scheduled_at": 1}
        ).status_code
        == 422
    )
    party = client.post("/api/v1/together/parties", headers=headers, json=base).json()
    other = person(client, "blockedguest")
    me = client.get("/api/v1/auth/me", headers=other).json()
    from app.modules.social.models import Block

    with session_factory() as db:
        db.add(Block(owner_id=account["user"]["id"], target_id=me["id"]))
        db.commit()
    assert client.get("/api/v1/together/parties", headers=other).json()["items"] == []
    assert (
        client.post("/api/v1/together/parties/" + party["id"] + "/join", headers=other).status_code
        == 404
    )
