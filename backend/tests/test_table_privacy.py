"""Private tables, room codes and friend invitations (DECISIONS 2026-11-12)."""

import time

from app.modules.food.models import Canteen

PARTIES = "/api/v1/together/parties"
SOCIAL = "/api/v1/social"


def person(client, name):
    r = client.post(
        "/api/v1/auth/register",
        json={"username": name, "display_name": name, "password": "synthetic-password-123"},
    )
    assert r.status_code == 201
    return {"Authorization": "Bearer " + r.json()["access_token"]}, r.json()["user"]["id"]


def befriend(client, first, second):
    assert (
        client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0]).status_code == 200
    )
    assert client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0]).status_code == 200


def open_table(client, host, visibility, key):
    payload = {
        "title": "Quiet lunch",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 3600,
        "capacity": 3,
        "client_key": key,
        "visibility": visibility,
    }
    r = client.post(PARTIES, headers=host[0], json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def explore_ids(client, viewer):
    return {p["id"] for p in client.get(PARTIES, headers=viewer[0]).json()["items"]}


def seed(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Synthetic venue", area="Test", source="fixture", is_demo=True))
        db.commit()


def test_private_table_hidden_until_invited_or_code(client, session_factory):
    seed(session_factory)
    host, friend, stranger, coder = (
        person(client, n) for n in ("phost", "pfriend", "pstranger", "pcoder")
    )
    table = open_table(client, host, "private", "private-key-01")
    assert table["visibility"] == "private" and len(table["room_code"]) == 6
    url = PARTIES + "/" + table["id"]
    # Strangers cannot list, open or join a private table by id.
    assert table["id"] not in explore_ids(client, stranger)
    assert client.get(url, headers=stranger[0]).status_code == 404
    assert client.post(url + "/join", headers=stranger[0]).status_code == 404
    # Only friends can be invited, and an invitation makes it visible.
    assert (
        client.post(url + "/invites", headers=host[0], json={"user_ids": [friend[1]]}).status_code
        == 403
    )
    befriend(client, host, friend)
    invited = client.post(url + "/invites", headers=host[0], json={"user_ids": [friend[1]]})
    assert invited.status_code == 200
    assert table["id"] in explore_ids(client, friend)
    seen = client.get(url, headers=friend[0]).json()
    assert seen["invited"] and seen["room_code"] is None
    assert client.post(url + "/join", headers=friend[0]).json()["joined"]
    # The room code lets anyone take a free seat; a wrong code reveals nothing.
    assert (
        client.post(
            PARTIES + "/join-by-code", headers=coder[0], json={"code": "ZZZZZZ"}
        ).status_code
        == 404
    )
    joined = client.post(
        PARTIES + "/join-by-code", headers=coder[0], json={"code": table["room_code"].lower()}
    )
    assert (
        joined.status_code == 200
        and joined.json()["joined"]
        and joined.json()["room_code"] == table["room_code"]
    )
    # Full now (capacity 3): the code does not bypass capacity.
    assert (
        client.post(
            PARTIES + "/join-by-code", headers=stranger[0], json={"code": table["room_code"]}
        ).status_code
        == 409
    )


def test_public_table_listed_and_code_respects_blocks(client, session_factory):
    seed(session_factory)
    host, guest, blocked = (person(client, n) for n in ("qhost", "qguest", "qblocked"))
    table = open_table(client, host, "public", "public-key-01")
    assert table["id"] in explore_ids(client, guest)
    assert client.post(SOCIAL + f"/blocks/{blocked[1]}", headers=host[0]).status_code == 204
    r = client.post(
        PARTIES + "/join-by-code", headers=blocked[0], json={"code": table["room_code"]}
    )
    assert r.status_code == 404
    # Non-members cannot invite; members only see the code after joining.
    assert client.get(PARTIES + "/" + table["id"], headers=guest[0]).json()["room_code"] is None
    r = client.post(
        PARTIES + "/" + table["id"] + "/invites", headers=guest[0], json={"user_ids": [host[1]]}
    )
    assert r.status_code == 404


def test_visibility_is_validated(client, session_factory):
    seed(session_factory)
    host = person(client, "rhost")
    payload = {
        "title": "x",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 3600,
        "capacity": 2,
        "client_key": "bad-visibility",
        "visibility": "secret",
    }
    assert client.post(PARTIES, headers=host[0], json=payload).status_code == 422
    assert (
        client.post(PARTIES + "/join-by-code", headers=host[0], json={"code": "AB"}).status_code
        == 422
    )
