"""End-to-end authorization and state transitions for the approved reform."""

import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select
from v2_support import CANTEEN_ID, blog_body, sample_photo, seed_canteen

from app.core.config import settings
from app.modules.social.interface import are_friends
from app.modules.social.models import Follow, Restriction
from app.modules.together.community_models import (
    ActivityAnswer,
    CreditLedger,
    MatchConnection,
    MatchQueue,
    MatchSlot,
)
from app.modules.together.matching import mutual_filters, similarity

API = "/api/v1"
S = API + "/social"
T = API + "/together"


@pytest.fixture
def world(client, session_factory, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "photos"))
    seed_canteen(session_factory)
    people = []
    for name in ("alice", "bobby", "carol", "david"):
        r = client.post(
            API + "/auth/register", json={"username": name, "password": "test-password-123"}
        )
        assert r.status_code == 201, r.text
        people.append(
            ({"Authorization": "Bearer " + r.json()["access_token"]}, r.json()["user"]["id"])
        )
    return people


def follow(client, a, b):
    r = client.post(S + "/follows/" + b[1], headers=a[0])
    assert r.status_code == 200, r.text
    return r.json()


def friend(client, a, b):
    follow(client, a, b)
    follow(client, b, a)
    for owner, follower in ((a, b), (b, a)):
        client.post(S + "/follow-requests/" + follower[1] + "/accept", headers=owner[0])


def direct(client, a, b):
    r = client.post(T + "/conversations/direct", headers=a[0], json={"user_id": b[1]})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def setup(client, person, **changes):
    body = {
        "age": 22,
        "gender": "woman",
        "preferred_gender": "any",
        "min_age": 18,
        "max_age": 40,
        "preferences": {"canteen_ids": [CANTEEN_ID]},
        "bio": "Food explorer",
    }
    body.update(changes)
    r = client.put(T + "/matching/profile", headers=person[0], json=body)
    assert r.status_code == 200, r.text
    return r.json()


def enable_discovery(client, person, **settings):
    r = client.put(T + "/matching/discovery", headers=person[0],
                   json={"enabled": True, **settings})
    assert r.status_code == 200, r.text
    return r.json()


def like(client, first, second, key=None):
    r = client.post(T + "/matching/swipes", headers=first[0], json={
        "target_id": second[1], "decision": "like",
        "client_key": key or "like-" + second[1],
    })
    assert r.status_code == 200, r.text
    return r.json()


def match_pair(client, first, second):
    for person in (first, second):
        enable_discovery(client, person)
    assert like(client, first, second)["status"] == "saved"
    result = like(client, second, first)
    assert result["status"] == "matched"
    return result


def test_directed_follows_private_requests_counts_and_privacy(client, world, session_factory):
    a, b, c, _ = world
    assert client.put(S + "/privacy", headers=a[0], json={"is_private": True}).status_code == 200
    assert follow(client, a, b)["follow_state"] == "Following"
    assert follow(client, b, a)["follow_state"] == "Requested"
    with session_factory() as db:
        assert not are_friends(db, a[1], b[1])
    assert client.get(S + "/counts", headers=a[0]).json() == {
        "friends": 0,
        "following": 1,
        "followers": 0,
    }
    assert client.post(S + "/follow-requests/" + b[1] + "/accept", headers=a[0]).status_code == 200
    with session_factory() as db:
        assert are_friends(db, a[1], b[1])
    assert client.get(S + "/counts", headers=a[0]).json() == {
        "friends": 1,
        "following": 1,
        "followers": 1,
    }
    client.delete(S + "/follows/" + b[1], headers=a[0])
    with session_factory() as db:
        assert not are_friends(db, a[1], b[1])
        assert db.get(Follow, (b[1], a[1])).status == "active"
    client.delete(S + "/followers/" + b[1], headers=a[0])
    assert client.get(S + "/counts", headers=a[0]).json() == {
        "friends": 0,
        "following": 0,
        "followers": 0,
    }
    follow(client, c, a)
    client.delete(S + "/follows/" + a[1], headers=c[0])
    assert client.get(S + "/connections?group=incoming", headers=a[0]).json() == []
    follow(client, c, a)
    client.delete(S + "/follow-requests/" + c[1], headers=a[0])
    assert client.get(S + "/connections?group=outgoing", headers=c[0]).json() == []
    follow(client, b, a)
    assert client.put(S + "/privacy", headers=a[0], json={"is_private": False}).status_code == 422
    assert (
        client.put(
            S + "/privacy", headers=a[0], json={"is_private": False, "approve_pending": True}
        ).status_code
        == 200
    )
    assert client.get(S + "/people/" + a[1], headers=b[0]).json()["following"]


def test_private_content_and_media_are_checked_server_side(client, world):
    a, b, c, _ = world
    post = client.post(
        S + "/posts",
        headers=a[0],
        json=blog_body(client, a[0], sample_photo(), visibility="public"),
    ).json()
    assert client.get(API + post["image_path"], headers=b[0]).status_code == 200
    client.put(S + "/privacy", headers=a[0], json={"is_private": True})
    follow(client, b, a)
    for suffix in ("", "/image", "/comments"):
        assert client.get(S + "/posts/" + post["id"] + suffix, headers=b[0]).status_code == 404
    assert client.get(S + "/posts?scope=community", headers=b[0]).json() == []
    shell = client.get(S + "/people/" + a[1], headers=b[0]).json()
    assert shell["bio"] is None and not shell["can_view_content"]
    client.post(S + "/follow-requests/" + b[1] + "/accept", headers=a[0])
    assert client.get(API + post["image_path"], headers=b[0]).status_code == 200
    assert client.get(API + post["image_path"], headers=c[0]).status_code == 404


def test_bio_profile_policy_public_private_and_directed_hide(client, world):
    a, b, c, _ = world
    alice_bio = "I enjoy soup noodles and slow lunches."
    bob_bio = "Always curious about new food."
    for person, name, bio in ((a, "Alice", alice_bio), (b, "Bob", bob_bio)):
        result = client.patch(API + "/auth/me", headers=person[0],
                              json={"display_name": name, "bio": bio})
        assert result.status_code == 200
    alice = S + "/people/" + a[1]
    assert client.get(alice).status_code == 401
    assert client.get(alice, headers=b[0]).json()["bio"] == alice_bio
    assert client.get(alice, headers=c[0]).json()["bio"] == alice_bio
    assert client.put(S + "/privacy", headers=a[0],
                      json={"is_private": True}).status_code == 200
    assert client.get(alice, headers=b[0]).json()["bio"] is None
    assert follow(client, b, a)["requested"]
    assert client.get(alice, headers=b[0]).json()["bio"] is None
    assert client.post(S + "/follow-requests/" + b[1] + "/accept",
                       headers=a[0]).status_code == 200
    assert client.get(alice, headers=b[0]).json()["bio"] == alice_bio
    assert client.get(alice, headers=c[0]).json()["bio"] is None
    assert client.delete(S + "/follows/" + a[1], headers=b[0]).status_code == 204
    assert client.get(alice, headers=b[0]).json()["bio"] is None
    assert client.get(S + "/people/" + b[1], headers=a[0]).json()["bio"] == bob_bio
    assert client.post(S + "/restrictions/" + b[1], headers=a[0]).status_code == 204
    assert client.get(alice, headers=b[0]).status_code == 404
    shell = client.get(S + "/people/" + b[1], headers=a[0])
    assert shell.status_code == 200
    assert shell.json()["bio"] is None and not shell.json()["can_view_content"]
    assert shell.json()["can_reconnect"]


def test_mutual_match_chat_bibi_meal_streak_and_friend_promotion(
    client, world, session_factory, monkeypatch
):
    a, b, outsider, _ = world
    setup(client, a, photo_base64=sample_photo())
    setup(client, b)
    client.put(S + "/privacy", headers=a[0], json={"is_private": True})
    match = match_pair(client, a, b)
    assert match["status"] == "matched"
    cid = match["conversation_id"]
    path = T + "/conversations/" + cid
    with session_factory() as db:
        assert not are_friends(db, a[1], b[1])
        assert db.scalar(select(func.count()).select_from(Follow)) == 0
    card = client.get(path, headers=b[0]).json()["matching_card"]
    assert "birth_date" not in card and "preferred_gender" not in card and card["age"] == 22
    assert client.get(API + card["photo_path"], headers=b[0]).status_code == 200
    assert client.get(API + card["photo_path"], headers=outsider[0]).status_code == 404
    message = {"client_key": "unique-message-1", "text": "Hello 🍜"}
    sent = client.post(path + "/messages", headers=a[0], json=message)
    assert sent.status_code == 200, sent.text
    assert (
        client.post(path + "/messages", headers=a[0], json=message).json()["id"]
        == sent.json()["id"]
    )
    assert (
        client.post(
            path + "/messages", headers=a[0], json={**message, "sender_id": b[1]}
        ).status_code
        == 422
    )
    assert client.get(path + "/messages", headers=outsider[0]).status_code == 404
    assert client.get(path, headers=b[0]).json()["unread"] == 1
    client.post(path + "/read", headers=b[0], json={"message_id": sent.json()["id"]})
    assert client.get(path, headers=b[0]).json()["unread"] == 0
    activity = client.post(
        path + "/activities",
        headers=a[0],
        json={"category": "play", "client_key": "secret-activity-1"},
    ).json()
    answer = path + "/activities/" + activity["id"] + "/answer"
    assert (
        client.post(answer, headers=a[0], json={"answer": "secret noodles"}).json()["answers"] == []
    )
    assert "secret noodles" not in client.get(path + "/activities", headers=b[0]).text
    revealed = client.post(answer, headers=b[0], json={"answer": "rice"}).json()
    assert revealed["status"] == "revealed" and len(revealed["answers"]) == 2
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(ActivityAnswer)) == 2
    planned = int(time.time()) + 3600
    meal = client.post(
        path + "/meals",
        headers=a[0],
        json={"client_key": "meal-invite-01", "canteen_id": CANTEEN_ID, "scheduled_at": planned},
    ).json()
    assert "id" in meal, meal
    meal_path = path + "/meals/" + meal["id"]
    assert client.post(meal_path + "/rsvp/accept", headers=b[0]).json()["status"] == "confirmed"
    assert client.post(meal_path + "/attendance", headers=a[0], json={}).status_code == 409
    monkeypatch.setattr("app.modules.together.meals.time.time", lambda: planned + 10)
    first = client.post(meal_path + "/attendance", headers=a[0], json={})
    assert first.status_code == 200, first.text
    assert first.json()["credited"] == []
    done = client.post(meal_path + "/attendance", headers=b[0], json={})
    assert done.status_code == 200, done.text
    assert len(done.json()["credited"]) == 1
    client.post(meal_path + "/attendance", headers=b[0], json={})
    assert client.get(T + "/streaks", headers=a[0]).json()[0]["count"] == 1
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(CreditLedger)) == 1
    friend(client, a, b)
    with session_factory() as db:
        assert db.get(MatchSlot, a[1]) is None and db.get(MatchSlot, b[1]) is None
        assert db.scalar(select(MatchConnection)).status == "friends"
    assert direct(client, a, b) == cid


def test_hide_is_directed_persistent_and_reconnect_requires_consent(client, world, session_factory):
    a, b, c, _ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    path = T + "/conversations/" + cid
    code = client.get(S + "/friend-code", headers=a[0]).json()["code"]
    client.post(
        path + "/messages", headers=a[0], json={"client_key": "old-message-1", "text": "Hello"}
    )
    assert client.post(S + "/restrictions/" + b[1], headers=a[0]).status_code == 204
    for endpoint in ("/search?q=alice", "/people/" + a[1]):
        r = client.get(S + endpoint, headers=b[0])
        assert r.status_code == 404 or r.json() == []
        assert "blocked" not in r.text
    assert client.post(S + "/friends", headers=b[0], json={"code": code}).status_code == 404
    assert client.get(path + "/messages", headers=b[0]).status_code == 404
    assert client.get(T + "/streaks", headers=b[0]).json() == []
    assert client.get(API + "/notifications", headers=b[0]).json()["items"] == []
    found = client.get(S + "/search?q=bobby", headers=a[0]).json()
    assert found[0]["can_reconnect"] and not found[0]["can_view_content"]
    with session_factory() as db:
        assert db.get(Restriction, (a[1], b[1])) is not None
    request = S + "/reconnections/" + b[1]
    assert client.post(request, headers=a[0]).status_code == 200
    assert client.post(request, headers=a[0]).status_code == 200
    assert len(client.get(S + "/reconnections", headers=b[0]).json()) == 1
    assert client.get(S + "/people/" + a[1], headers=b[0]).status_code == 404
    assert (
        client.post(T + "/conversations/direct", headers=b[0], json={"user_id": a[1]}).status_code
        == 404
    )
    assert client.post(S + "/reconnections/" + a[1] + "/accept", headers=c[0]).status_code == 404
    accepted = client.post(S + "/reconnections/" + a[1] + "/accept", headers=b[0])
    assert accepted.status_code == 200, accepted.text
    with session_factory() as db:
        assert are_friends(db, a[1], b[1])
        assert db.get(Restriction, (a[1], b[1])) is None
    new_cid = direct(client, a, b)
    assert new_cid != cid
    assert client.get(path + "/messages", headers=b[0]).status_code == 404
    assert (
        client.get(T + "/conversations/" + new_cid + "/messages", headers=b[0]).json()["items"]
        == []
    )


def test_reconnect_cannot_bypass_reverse_restriction_or_hard_block(client, world):
    a, b, *_ = world
    for actor, other in ((a, b), (b, a)):
        client.post(S + "/restrictions/" + other[1], headers=actor[0])
    assert client.post(S + "/reconnections/" + b[1], headers=a[0]).status_code == 404
    assert client.post(S + "/reconnections/" + a[1], headers=b[0]).status_code == 404
    client.post(S + "/blocks/" + b[1], headers=a[0])
    client.delete(S + "/blocks/" + b[1], headers=a[0])
    assert client.post(S + "/reconnections/" + b[1], headers=a[0]).status_code == 404


def test_groups_revalidate_friendship_and_hide_leaves_and_redacts(client, world):
    a, b, c, d = world
    friend(client, a, b)
    friend(client, a, c)
    body = {"name": "Lunch crew", "friends": [b[1], c[1]], "client_key": "new-group-key-1"}
    created = client.post(T + "/groups", headers=a[0], json=body)
    assert created.status_code == 200, created.text
    group = created.json()
    assert len(group["members"]) == 1
    gid = group["id"]
    assert client.post(T + "/groups", headers=a[0], json=body).json()["id"] == gid
    assert client.get(T + "/conversations/" + gid, headers=b[0]).status_code == 404
    client.delete(S + "/follows/" + b[1], headers=a[0])
    assert (
        client.post(T + "/groups/" + gid + "/invitations/accept", headers=b[0]).status_code == 404
    )
    follow(client, a, b)
    assert (
        client.post(T + "/groups/" + gid + "/invitations/accept", headers=b[0]).status_code == 200
    )
    assert (
        client.post(T + "/groups/" + gid + "/invitations/accept", headers=c[0]).status_code == 200
    )
    path = T + "/conversations/" + gid
    client.post(
        path + "/messages",
        headers=a[0],
        json={"client_key": "group-message-a", "text": "Private history"},
    )
    assert (
        client.post(
            T + "/groups/" + gid + "/invitations", headers=b[0], json={"user_id": d[1]}
        ).status_code
        == 404
    )
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    assert client.get(path, headers=a[0]).status_code == 404
    remaining = client.get(path, headers=b[0]).json()
    assert len(remaining["members"]) == 2 and remaining["owner_id"] != a[1]
    history = client.get(path + "/messages", headers=b[0]).json()["items"]
    assert history[0]["kind"] == "unavailable" and history[0]["sender_id"] is None
    assert "Private history" not in str(history)


def test_mutual_filters_and_normalized_ranking():
    a = SimpleNamespace(
        age=22, birth_date=None, gender="woman", preferred_gender="man", min_age=20, max_age=26
    )
    b = SimpleNamespace(
        age=25, birth_date=None, gender="man", preferred_gender="woman", min_age=21, max_age=24
    )
    assert mutual_filters(a, b)
    b.min_age = 23
    assert not mutual_filters(a, b)
    b.min_age, b.preferred_gender = 18, "man"
    assert not mutual_filters(a, b)
    a = {"dish_ids": [1], "canteen_ids": [2]}
    assert similarity(a, a) > similarity(a, {"dish_ids": list(range(1, 51)), "canteen_ids": [2]})
    assert similarity(a, {"canteen_ids": [2]}) < similarity(a, a)
    assert similarity({}, {}) == 0


def test_mutual_swipe_retries_and_friends_exclusion(client, world, session_factory):
    a, b, c, d = world
    for person in world:
        setup(client, person)
        enable_discovery(client, person)
    friend(client, a, b)
    cards = client.get(T + "/matching/candidates", headers=a[0]).json()["items"]
    assert b[1] not in {card["user_id"] for card in cards}
    like(client, c, d)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: like(client, d, c), range(4)))
    assert all(r["status"] == "matched" for r in results)
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(MatchConnection)) == 1
        assert db.scalar(select(func.count()).select_from(MatchSlot)) == 0


def test_retired_queue_cannot_automatically_match(client, world, session_factory):
    for person in world:
        setup(client, person)
        r = client.post(T + "/matching/queue", headers=person[0],
                        json={"share_matching_card": True})
        assert r.status_code == 410
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(MatchQueue)) == 0
        assert db.scalar(select(func.count()).select_from(MatchConnection)) == 0


def test_group_meal_rsvp_attendance_and_later_member_credit(
    client, world, monkeypatch, session_factory
):
    a, b, c, d = world
    for other in (b, c, d):
        friend(client, a, other)
    group = client.post(
        T + "/groups",
        headers=a[0],
        json={"name": "Table", "friends": [b[1], c[1]], "client_key": "group-meal-key"},
    ).json()
    gid = group["id"]
    for person in (b, c):
        assert (
            client.post(T + f"/groups/{gid}/invitations/accept", headers=person[0]).status_code
            == 200
        )
    path = T + f"/conversations/{gid}"
    now = int(time.time())
    meal_input = {
        "canteen_id": CANTEEN_ID,
        "scheduled_at": now + 1000,
        "client_key": "group-meal-1",
    }
    first = client.post(path + "/meals", headers=a[0], json=meal_input).json()
    assert client.post(path + "/meals", headers=a[0], json=meal_input).json()["id"] == first["id"]
    assert (
        client.post(path + f"/meals/{first['id']}/rsvp/accept", headers=b[0]).json()["status"]
        == "confirmed"
    )
    # A new proposal preserves the previous event and requires each RSVP again.
    changed = client.post(
        path + "/meals",
        headers=b[0],
        json={
            **meal_input,
            "scheduled_at": now + 2000,
            "client_key": "counterproposal-1",
            "previous_id": first["id"],
        },
    ).json()
    assert changed["revision"] == 2
    old = next(
        m for m in client.get(path + "/meals", headers=a[0]).json() if m["id"] == first["id"]
    )
    # Suggestions do not replace an agreed plan.
    assert old["status"] == "confirmed"
    assert {r["user_id"]: r["rsvp"] for r in changed["attendees"]} == {
        a[1]: "pending",
        b[1]: "accepted",
        c[1]: "pending",
    }
    assert (
        client.post(path + f"/meals/{first['id']}/attendance", headers=a[0], json={}).status_code
        == 409
    )
    mp = path + "/meals/" + changed["id"]
    for person in (a, c):
        assert client.post(mp + "/rsvp/accept", headers=person[0]).status_code == 200
    # D joins after the invitation snapshot and cannot gain historical attendance.
    monkeypatch.setattr("app.modules.together.meals.time.time", lambda: now + 10)
    assert (
        client.post(
            T + f"/groups/{gid}/invitations", headers=a[0], json={"user_id": d[1]}
        ).status_code
        == 200
    )
    assert client.post(T + f"/groups/{gid}/invitations/accept", headers=d[0]).status_code == 200
    monkeypatch.setattr("app.modules.together.meals.time.time", lambda: now + 2010)
    for person in (a, b):
        assert client.post(mp + "/attendance", headers=person[0], json={}).status_code == 200
    assert client.post(mp + "/attendance", headers=d[0], json={}).status_code == 403
    with session_factory() as db:
        ledger = list(db.scalars(select(CreditLedger).where(CreditLedger.meal_id == changed["id"])))
        assert len(ledger) == 2
        assert all(set(r.attendees) == {a[1], b[1]} for r in ledger)
    assert client.post(mp + "/attendance", headers=c[0], json={}).status_code == 200
    group_credit = client.get(path, headers=a[0]).json()["streak"]
    assert group_credit["count"] == 1
    with session_factory() as db:
        ledger = list(db.scalars(select(CreditLedger).where(CreditLedger.meal_id == changed["id"])))
        assert len(ledger) == 4  # three real pairs, one group event
        assert all(d[1] not in r.attendees for r in ledger)
        assert len(next(r for r in ledger if r.scope_key.startswith("group:")).attendees) == 3


def test_denied_streak_credit_cannot_be_gained_by_retry_later(
    client, world, session_factory, monkeypatch
):
    a, b, *_ = world
    friend(client, a, b)
    path = T + "/conversations/" + direct(client, a, b)
    now = int(time.time())
    ids = []
    for i in (1, 2):
        meal = client.post(
            path + "/meals",
            headers=a[0],
            json={
                "canteen_id": CANTEEN_ID,
                "scheduled_at": now + i * 100,
                "client_key": "spacing-meal-" + str(i),
            },
        ).json()
        ids.append(meal["id"])
        client.post(path + f"/meals/{meal['id']}/rsvp/accept", headers=b[0])
    for i, mid in enumerate(ids):
        monkeypatch.setattr(
            "app.modules.together.meals.time.time", lambda i=i: now + (i + 1) * 100 + 10
        )
        for person in (a, b):
            assert (
                client.post(
                    path + f"/meals/{mid}/attendance", headers=person[0], json={}
                ).status_code
                == 200
            )
    with session_factory() as db:
        assert sorted(r.credited for r in db.scalars(select(CreditLedger))) == [0, 1]
    monkeypatch.setattr("app.modules.together.meals.time.time", lambda: now + 4 * 3600)
    for person in (a, b):
        client.post(path + f"/meals/{ids[1]}/attendance", headers=person[0], json={})
    assert client.get(T + "/streaks", headers=a[0]).json()[0]["count"] == 1


def test_reconnection_decline_cancel_keeps_restriction_and_limits_spam(
    client, world, session_factory, monkeypatch
):
    a, b, *_ = world
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    request = S + "/reconnections/" + b[1]
    client.post(request, headers=a[0])
    assert client.post(request + "/cancel", headers=a[0]).json()["status"] == "cancelled"
    assert client.post(request, headers=a[0]).status_code == 429
    with session_factory() as db:
        assert db.get(Restriction, (a[1], b[1]))
    from app.modules.social.models import Reconnection

    with session_factory() as db:
        db.get(Reconnection, (a[1], b[1])).updated_at -= 86401
        db.commit()
    assert client.post(request, headers=a[0]).status_code == 200
    assert (
        client.post(S + "/reconnections/" + a[1] + "/decline", headers=b[0]).json()["status"]
        == "declined"
    )
    with session_factory() as db:
        assert db.get(Restriction, (a[1], b[1]))
        assert not are_friends(db, a[1], b[1])


def test_hide_cancels_pending_meals_activities_and_hides_legacy_history(
    client, world, session_factory
):
    from app.modules.together.models import TogetherSession

    a, b, c, _ = world
    friend(client, a, b)
    path = T + "/conversations/" + direct(client, a, b)
    activity = client.post(
        path + "/activities", headers=a[0], json={"category": "play", "client_key": "cancel-bibi-1"}
    ).json()
    meal = client.post(
        path + "/meals",
        headers=a[0],
        json={
            "canteen_id": CANTEEN_ID,
            "scheduled_at": int(time.time()) + 100,
            "client_key": "cancel-meal-1",
        },
    ).json()
    legacy = client.post(
        T + "/sessions", headers=a[0], json={"friend_id": b[1], "canteen_id": CANTEEN_ID}
    ).json()
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    assert client.get(T + "/sessions/" + legacy["id"], headers=b[0]).status_code == 404
    assert client.get(T + "/sessions", headers=b[0]).json() == []
    assert (
        client.post(
            path + "/messages", headers=b[0], json={"text": "Bypass", "client_key": "bypass-key-1"}
        ).status_code
        == 404
    )
    assert client.get(path + "/activities", headers=b[0]).status_code == 404
    from app.modules.together.community_models import Activity, Meal

    with session_factory() as db:
        assert db.get(Activity, activity["id"]).status == "cancelled"
        assert db.get(Meal, meal["id"]).status == "cancelled"
        assert db.get(TogetherSession, legacy["id"]).status == "cancelled"


def test_one_way_follow_and_common_group_do_not_allow_dm(client, world):
    a, b, c, _ = world
    follow(client, a, b)
    assert (
        client.post(T + "/conversations/direct", headers=a[0], json={"user_id": b[1]}).status_code
        == 404
    )
    friend(client, c, a)
    friend(client, c, b)
    group = client.post(
        T + "/groups",
        headers=c[0],
        json={"name": "Common table", "friends": [a[1], b[1]], "client_key": "common-table-1"},
    ).json()
    for person in (a, b):
        client.post(T + f"/groups/{group['id']}/invitations/accept", headers=person[0])
    assert (
        client.post(T + "/conversations/direct", headers=a[0], json={"user_id": b[1]}).status_code
        == 404
    )
    follow(client, b, a)
    cid = direct(client, a, b)
    client.post(
        T + f"/conversations/{cid}/messages",
        headers=a[0],
        json={"text": "Hello", "client_key": "lost-dm-1"},
    )
    client.delete(S + "/follows/" + b[1], headers=a[0])
    assert client.get(T + f"/conversations/{cid}/messages", headers=b[0]).status_code == 404
    assert all(
        n["target_id"] != cid
        for n in client.get(API + "/notifications", headers=b[0]).json()["items"]
    )


def test_distinct_workers_can_create_multiple_mutual_matches(client, world, session_factory):
    a, b, c, _ = world
    for person in (a, b, c):
        setup(client, person)
        enable_discovery(client, person)
    like(client, c, a)
    like(client, c, b)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda person: like(client, person, c), (a, b)))
    assert [r["status"] for r in results] == ["matched", "matched"]
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(MatchSlot)) == 0
        assert db.scalar(select(func.count()).select_from(MatchConnection)) == 2


def test_matching_never_relaxes_age_gender_or_restrictions(client, world):
    a, b, *_ = world
    setup(client, a, preferred_gender="man")
    setup(client, b, gender="woman")
    enable_discovery(client, a)
    enable_discovery(client, b)
    def empty():
        assert client.get(T + "/matching/candidates", headers=a[0]).json()["items"] == []
        assert client.post(T + "/matching/swipes", headers=a[0], json={
            "target_id": b[1], "decision": "like", "client_key": "invalid-eligibility",
        }).status_code == 404
    empty()
    setup(client, b, gender="man", min_age=30)
    empty()
    setup(client, b, gender="man", min_age=18)
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    empty()


def test_canonical_dish_taxonomy_supports_ranking_without_name_comparison():
    from app.modules.together.matching import ranked_preferences

    catalog = {
        "dishes": [
            {"id": 1, "name": "Different label", "tags": ["noodles"]},
            {"id": 2, "name": "Unrelated label", "tags": ["noodles"]},
            {"id": 3, "name": "Different label", "tags": ["rice"]},
        ]
    }
    first = ranked_preferences({"dish_ids": [1]}, catalog)
    nearby = ranked_preferences({"dish_ids": [2]}, catalog)
    other = ranked_preferences({"dish_ids": [3]}, catalog)
    assert similarity(first, first) > similarity(first, nearby) > similarity(first, other)
    assert "shop_ids" not in first  # the current dish schema has no shop relationship


def test_group_photo_is_private_and_hidden_uploader_cannot_leak_through_history(client, world):
    a, b, c, outsider = world
    friend(client, a, b)
    friend(client, a, c)
    group = client.post(
        T + "/groups",
        headers=a[0],
        json={
            "friends": [b[1], c[1]],
            "client_key": "private-group-art",
            "photo_base64": sample_photo(),
        },
    )
    assert group.status_code == 200, group.text
    data = group.json()
    assert data["name"] == "Meal buddies"
    path = API + data["photo_path"]
    assert client.get(path, headers=a[0]).status_code == 200
    assert client.get(path, headers=b[0]).status_code == 404  # pending invitation is not membership
    assert client.get(path, headers=outsider[0]).status_code == 404
    for person in (b, c):
        assert (
            client.post(
                T + f"/groups/{data['id']}/invitations/accept", headers=person[0]
            ).status_code
            == 200
        )
        assert client.get(path, headers=person[0]).status_code == 200
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    assert client.get(path, headers=b[0]).status_code == 404
    assert client.get(T + "/conversations/" + data["id"], headers=b[0]).json()["photo_path"] is None
    assert client.get(path, headers=c[0]).status_code == 200  # unrelated members keep group history
    assert client.get(path, headers=a[0]).status_code == 404  # uploader left the group


def test_legacy_login_email_is_not_a_public_handle_or_a_hide_lookup_bypass(
    client, world, session_factory
):
    from app.modules.auth.models import User

    a, b, *_ = world
    with session_factory() as db:
        db.get(User, a[1]).username = "legacy.private@example.com"
        db.commit()
    shell = client.get(S + "/people/" + a[1], headers=b[0])
    assert shell.status_code == 200
    assert shell.json()["username"] is None
    assert "legacy.private" not in shell.text
    assert client.get(S + "/search?q=legacy.private", headers=b[0]).json() == []
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    for body in ({"email": "legacy.private@example.com"}, {"friend_id": a[1]}):
        hidden = client.post(T + "/sessions", headers=b[0], json={**body, "canteen_id": CANTEEN_ID})
        assert hidden.status_code == 404
        assert "block" not in hidden.text.lower()
    assert client.get(S + "/people/" + a[1], headers=b[0]).status_code == 404
