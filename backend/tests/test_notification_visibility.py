from sqlalchemy import select
from test_chat_rules import TOGETHER, say
from test_table_privacy import PARTIES, befriend, open_table, person, seed

from app.modules.notifications.models import Notification

NOTIFICATIONS = "/api/v1/notifications"


def kinds(client, who):
    feed = client.get("/api/v1/notifications", headers=who[0]).json()
    return [item["kind"] for item in feed["items"]]


def test_table_invite_reaches_the_invited_friend_until_the_table_closes(client, session_factory):
    seed(session_factory)
    host, guest = person(client, "invite_host"), person(client, "invite_guest")
    befriend(client, host, guest)
    table = open_table(client, host, "private", "invite-visible-key")
    assert client.post(PARTIES + "/" + table["id"] + "/invites", headers=host[0],
                       json={"user_ids": [guest[1]]}).status_code == 200
    assert "table_invite" in kinds(client, guest)

    assert client.post(PARTIES + "/" + table["id"] + "/cancel", headers=host[0]).status_code == 200
    assert "table_invite" not in kinds(client, guest)


def test_stranger_message_request_reaches_its_recipient(client):
    sender, recipient = person(client, "request_sender"), person(client, "request_recipient")
    chat = client.post(TOGETHER + "/conversations/direct", headers=sender[0],
                       json={"user_id": recipient[1]}).json()
    assert say(client, sender, chat["id"], "Hello").status_code == 200
    assert "message_request" in kinds(client, recipient)


def test_read_target_updates_only_visible_unread_rows_of_the_caller(client, session_factory):
    owner, actor, other = (person(client, name) for name in ("post_owner", "post_actor", "other"))

    def post(visibility):
        response = client.post(
            "/api/v1/social/posts", headers=owner[0],
            json={"purpose": "question", "caption": "Lunch?", "visibility": visibility},
        )
        assert response.status_code == 201, response.text
        return response.json()["id"]

    target, unrelated, private = post("public"), post("public"), post("private")
    with session_factory() as db:
        rows = [
            Notification(
                recipient_id=recipient, actor_id=sender, kind=kind, target_type="post",
                target_id=identifier, group_key="social", created_at=1,
                read_at=1 if already_read else None,
            )
            for recipient, sender, kind, identifier, already_read in (
                (owner[1], actor[1], "like", target, False),
                (owner[1], actor[1], "comment", target, False),
                (owner[1], actor[1], "like", target, True),
                (owner[1], actor[1], "like", unrelated, False),
                (other[1], actor[1], "like", target, False),
                (other[1], owner[1], "like", private, False),
            )
        ]
        db.add_all(rows)
        db.commit()
        ids = [row.id for row in rows]

    url = NOTIFICATIONS + "/read-target"
    payload = {"target_type": "post", "target_id": target}
    assert client.post(url, json=payload).status_code == 401
    before = client.get(NOTIFICATIONS + "/summary", headers=owner[0]).json()
    assert before["total"] == 3
    assert client.get(NOTIFICATIONS, headers=owner[0]).status_code == 200
    assert client.get(NOTIFICATIONS + "/summary", headers=owner[0]).json() == before

    for unmatched in ({"target_type": "other", "target_id": target},
                      {"target_type": "post", "target_id": "missing"}):
        result = client.post(url, headers=owner[0], json=unmatched)
        assert result.status_code == 200
        assert result.json() == before
    result = client.post(url, headers=other[0], json={**payload, "target_id": private})
    assert result.status_code == 200
    assert result.json() == client.get(NOTIFICATIONS + "/summary", headers=other[0]).json()

    for invalid in ({"target_type": ""}, {"target_type": "x" * 17}, {"target_id": ""},
                    {"target_id": "x" * 101},
                    {"target_id": 1}, {"recipient_id": other[1]}):
        assert client.post(url, headers=owner[0], json={**payload, **invalid}).status_code == 422

    result = client.post(url, headers=owner[0], json=payload)
    assert result.status_code == 200
    assert result.json()["total"] == 1
    assert result.json()["targets"] == [
        {"target_type": "post", "target_id": unrelated, "kind": "like", "count": 1}
    ]
    assert client.post(url, headers=owner[0], json=payload).json() == result.json()
    with session_factory() as db:
        read_at = [db.get(Notification, identifier).read_at for identifier in ids]
        assert all(read_at[:2])
        assert read_at[2:] == [1, None, None, None]


def test_legacy_self_rows_stay_stored_but_are_hidden(client, session_factory):
    owner = person(client, "legacy_owner")
    with session_factory() as db:
        db.add_all([
            Notification(
                recipient_id=owner[1], actor_id=owner[1], kind=kind, target_type="progress",
                target_id="legacy", group_key="social", created_at=1,
            )
            for kind in ("quest_completed", "level_up", "unlock")
        ])
        db.commit()

    assert client.get(NOTIFICATIONS, headers=owner[0]).json()["items"] == []
    assert client.get(NOTIFICATIONS + "/summary", headers=owner[0]).json() == {
        "total": 0, "social": 0, "together": 0, "incoming": 0, "watermark": 0, "targets": [],
    }
    with session_factory() as db:
        assert len(list(db.scalars(select(Notification)))) == 3
