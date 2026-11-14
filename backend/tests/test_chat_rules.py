"""Table chats delete themselves after the meal; anyone can send a message request (2026-11-12)."""

import time
import uuid

import pytest
from sqlalchemy import func, select

from app.modules.food.models import Canteen
from app.modules.together.community_models import Message
from app.modules.together.party_models import Party

API = "/api/v1"
TOGETHER = API + "/together"


def person(client, name):
    r = client.post(
        API + "/auth/register",
        json={"username": name, "display_name": name, "password": "synthetic-password-123"},
    )
    assert r.status_code == 201
    return {"Authorization": "Bearer " + r.json()["access_token"]}, r.json()["user"]["id"]


def say(client, who, conversation, text):
    return client.post(
        f"{TOGETHER}/conversations/{conversation}/messages",
        headers=who[0],
        json={"kind": "text", "text": text, "client_key": uuid.uuid4().hex},
    )


def table_with_chat(client, session_factory, key):
    with session_factory() as db:
        if db.get(Canteen, 1) is None:
            db.add(
                Canteen(id=1, name="Synthetic venue", area="Test", source="fixture", is_demo=True)
            )
            db.commit()
    host, guest = person(client, key + "h"), person(client, key + "g")
    payload = {
        "title": "Chatty lunch",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 3600,
        "capacity": 3,
        "client_key": key + "-table-key",
    }
    party = client.post(TOGETHER + "/parties", headers=host[0], json=payload).json()
    assert (
        client.post(f"{TOGETHER}/parties/{party['id']}/join", headers=guest[0]).status_code == 200
    )
    chat = party["conversation_id"]
    assert say(client, host, chat, "See you at noon").status_code == 200
    return host, guest, party, chat


def count_messages(session_factory, chat):
    with session_factory() as db:
        return db.scalar(
            select(func.count()).select_from(Message).where(Message.conversation_id == chat)
        )


def test_table_chat_is_deleted_two_hours_after_the_meal(client, session_factory):
    host, guest, party, chat = table_with_chat(client, session_factory, "expire")
    listed = client.get(TOGETHER + "/conversations", headers=guest[0]).json()
    row = next(c for c in listed if c["id"] == chat)
    assert row["table_id"] == party["id"] and row["expires_at"] == party["scheduled_at"] + 7200
    assert row["last_message"]["text"] == "See you at noon"
    with session_factory() as db:
        db.get(Party, party["id"]).scheduled_at = int(time.time()) - 7201
        db.commit()
    assert all(
        c["id"] != chat for c in client.get(TOGETHER + "/conversations", headers=host[0]).json()
    )
    assert client.get(f"{TOGETHER}/conversations/{chat}", headers=host[0]).status_code == 410
    assert say(client, guest, chat, "late").status_code == 410
    assert count_messages(session_factory, chat) == 0


def test_cancelled_table_chat_is_deleted_at_once(client, session_factory):
    host, guest, party, chat = table_with_chat(client, session_factory, "cancel")
    assert (
        client.post(f"{TOGETHER}/parties/{party['id']}/cancel", headers=host[0]).status_code == 200
    )
    assert (
        client.get(f"{TOGETHER}/conversations/{chat}/messages", headers=guest[0]).status_code == 410
    )
    assert count_messages(session_factory, chat) == 0


@pytest.mark.parametrize("cursor", ["before", "after"])
def test_message_cursor_cannot_overflow_sqlite(client, session_factory, cursor):
    host, _, _, chat = table_with_chat(client, session_factory, "overflow")
    response = client.get(f"{TOGETHER}/conversations/{chat}/messages",
                          headers=host[0], params={cursor: 2**63})
    assert response.status_code == 422


def test_message_request_one_message_then_accept(client):
    asker, other = person(client, "asker"), person(client, "other")
    chat = client.post(
        TOGETHER + "/conversations/direct", headers=asker[0], json={"user_id": other[1]}
    ).json()
    assert chat["request"] == {"status": "pending", "from_me": True}
    assert say(client, asker, chat["id"], "Hi from the noodle table").status_code == 200
    assert say(client, asker, chat["id"], "again").status_code == 409
    inbox = client.get(TOGETHER + "/conversations", headers=other[0]).json()
    seen = next(c for c in inbox if c["id"] == chat["id"])
    assert seen["request"] == {"status": "pending", "from_me": False}
    assert (
        client.post(
            f"{TOGETHER}/conversations/{chat['id']}/request/accept", headers=asker[0]
        ).status_code
        == 404
    )
    accepted = client.post(
        f"{TOGETHER}/conversations/{chat['id']}/request/accept", headers=other[0]
    ).json()
    assert accepted["request"] is None
    assert say(client, asker, chat["id"], "Thanks!").status_code == 200


def test_reply_accepts_and_decline_deletes(client, session_factory):
    a, b, c = person(client, "reqa"), person(client, "reqb"), person(client, "reqc")
    first = client.post(
        TOGETHER + "/conversations/direct", headers=a[0], json={"user_id": b[1]}
    ).json()
    say(client, a, first["id"], "hello")
    assert say(client, b, first["id"], "hi back").status_code == 200
    assert (
        client.get(f"{TOGETHER}/conversations/{first['id']}", headers=a[0]).json()["request"]
        is None
    )
    second = client.post(
        TOGETHER + "/conversations/direct", headers=c[0], json={"user_id": b[1]}
    ).json()
    say(client, c, second["id"], "spam?")
    declined = client.post(f"{TOGETHER}/conversations/{second['id']}/request/decline", headers=b[0])
    assert declined.status_code == 200
    assert count_messages(session_factory, second["id"]) == 0
    assert client.get(f"{TOGETHER}/conversations/{second['id']}", headers=c[0]).status_code == 404
    again = client.post(TOGETHER + "/conversations/direct", headers=c[0], json={"user_id": b[1]})
    assert again.status_code == 409


def test_blocked_or_self_cannot_request(client):
    a, b = person(client, "blka"), person(client, "blkb")
    assert client.post(API + f"/social/blocks/{a[1]}", headers=b[0]).status_code == 204
    assert (
        client.post(
            TOGETHER + "/conversations/direct", headers=a[0], json={"user_id": b[1]}
        ).status_code
        == 404
    )
    assert (
        client.post(
            TOGETHER + "/conversations/direct", headers=a[0], json={"user_id": a[1]}
        ).status_code
        == 422
    )


def test_unread_badge_and_recent_tablemates(client, session_factory):
    host, guest, party, chat = table_with_chat(client, session_factory, "badge")
    counts = client.get(TOGETHER + "/conversations/unread", headers=guest[0]).json()
    assert counts == {"messages": 1, "requests": 0}
    recent = client.get(TOGETHER + "/people/recent", headers=guest[0]).json()
    assert [p["user_id"] for p in recent] == [host[1]]
    assert recent[0]["table_title"] == "Chatty lunch" and recent[0]["friend"] is False
    stranger = person(client, "badgestranger")
    asked = client.post(
        TOGETHER + "/conversations/direct", headers=stranger[0], json={"user_id": guest[1]}
    ).json()
    say(client, stranger, asked["id"], "hello")
    counts = client.get(TOGETHER + "/conversations/unread", headers=guest[0]).json()
    assert counts == {"messages": 2, "requests": 1}
    assert client.get(TOGETHER + "/people/recent", headers=stranger[0]).json() == []
    seen = client.get(f"{TOGETHER}/conversations/{chat}", headers=guest[0]).json()
    assert seen["last_read_id"] == 0
