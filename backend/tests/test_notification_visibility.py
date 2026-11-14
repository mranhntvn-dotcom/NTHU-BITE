from test_chat_rules import TOGETHER, say
from test_table_privacy import PARTIES, befriend, open_table, person, seed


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
