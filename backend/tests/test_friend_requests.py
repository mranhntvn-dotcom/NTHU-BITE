"""Friend = mutual follow (DECISIONS 2026-11-12): requests, acceptance and unfriend."""

from test_connections import SOCIAL, people  # noqa: F401  (pytest fixture)


def state(client, viewer, target):
    response = client.get(SOCIAL + f"/people/{target[1]}", headers=viewer[0])
    assert response.status_code == 200
    return response.json()


def test_accepting_a_friend_request_makes_both_follow(client, people):  # noqa: F811
    first, second, _, _ = people
    sent = client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0])
    assert sent.status_code == 200
    assert sent.json()["friend_status"] == "outgoing" and sent.json()["following"]
    assert state(client, second, first)["friend_status"] == "incoming"
    accepted = client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0])
    assert accepted.status_code == 200
    body = accepted.json()
    assert body["friend_status"] == "friends" and body["following"] and body["followed_by"]
    assert state(client, first, second)["friend_status"] == "friends"
    # A repeated request between friends changes nothing.
    again = client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0])
    assert again.json()["friend_status"] == "friends"


def test_follow_back_is_friendship_and_unfollow_ends_it(client, people):  # noqa: F811
    first, second, _, _ = people
    assert client.post(SOCIAL + f"/follows/{second[1]}", headers=first[0]).status_code == 200
    assert state(client, first, second)["friend_status"] == "none"
    assert client.post(SOCIAL + f"/follows/{first[1]}", headers=second[0]).status_code == 200
    assert state(client, first, second)["friend_status"] == "friends"
    assert client.delete(SOCIAL + f"/follows/{second[1]}", headers=first[0]).status_code == 204
    after = state(client, first, second)
    assert after["friend_status"] == "none" and after["followed_by"]


def test_unfriend_removes_both_follows(client, people):  # noqa: F811
    first, second, _, _ = people
    client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0])
    client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0])
    assert client.delete(SOCIAL + f"/friends/{second[1]}", headers=first[0]).status_code == 204
    after = state(client, first, second)
    assert after["friend_status"] == "none"
    assert not after["following"] and not after["followed_by"]


def test_request_to_private_account_and_decline(client, people):  # noqa: F811
    first, second, outsider, _ = people
    assert (
        client.put(SOCIAL + "/privacy", headers=second[0], json={"is_private": True}).status_code
        == 200
    )
    sent = client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0]).json()
    assert sent["friend_status"] == "outgoing" and not sent["following"] and sent["requested"]
    # Only the recipient can accept; the sender and outsiders cannot.
    assert client.post(SOCIAL + f"/friends/{second[1]}/accept", headers=first[0]).status_code == 404
    assert (
        client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=outsider[0]).status_code == 404
    )
    assert (
        client.delete(SOCIAL + f"/follow-requests/{first[1]}", headers=second[0]).status_code == 204
    )
    assert state(client, first, second)["friend_status"] == "none"
    assert client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0]).status_code == 404


def test_block_clears_a_pending_request(client, people):  # noqa: F811
    first, second, _, _ = people
    client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0])
    assert client.post(SOCIAL + f"/blocks/{first[1]}", headers=second[0]).status_code == 204
    assert client.delete(SOCIAL + f"/blocks/{first[1]}", headers=second[0]).status_code == 204
    assert state(client, second, first)["friend_status"] == "none"
    assert (
        client.post(SOCIAL + f"/friends/{second[1]}/request", headers=first[0]).status_code == 200
    )


def test_cannot_request_yourself(client, people):  # noqa: F811
    first = people[0]
    assert client.post(SOCIAL + f"/friends/{first[1]}/request", headers=first[0]).status_code == 422
