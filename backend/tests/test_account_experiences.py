"""Product refinements must preserve the underlying access and consent rules."""

import time
from types import SimpleNamespace

import pytest
import test_accounts_together_reform as reform_fixtures
from sqlalchemy import func, select
from test_accounts_together_reform import (
    API,
    S,
    T,
    direct,
    follow,
    friend,
    match_pair,
    setup,
)
from v2_support import CANTEEN_ID

from app.modules.food.models import Dish
from app.modules.notifications.interface import emit
from app.modules.notifications.models import Notification
from app.modules.together.community_models import Activity, CreditLedger, Message
from app.modules.together.experience_models import MatchReceipt

world = reform_fixtures.world


@pytest.fixture(autouse=True)
def menu(world, session_factory):
    with session_factory() as db:
        db.add(
            Dish(
                id=991,
                canteen_id=CANTEEN_ID,
                name="Test noodles",
                price_twd=80,
                diet="vegan",
                tags=["noodles"],
                source="test fixture",
                is_demo=True,
            )
        )
        db.commit()


def test_preferences_are_private_persistent_and_control_notifications(
    client, world, session_factory
):
    a, b, *_ = world
    defaults = client.get(API + "/auth/preferences", headers=a[0]).json()
    assert defaults["default_post_visibility"] == "private"
    changed = {**defaults, "bibi_suggestions": False, "social_notifications": False}
    assert client.put(API + "/auth/preferences", headers=a[0], json=changed).json() == changed
    assert client.get(API + "/auth/me", headers=a[0]).json()["preferences"] == changed
    assert client.get(API + "/auth/preferences", headers=b[0]).json() == defaults
    assert (
        client.put(
            API + "/auth/preferences", headers=a[0], json={**changed, "user_id": b[1]}
        ).status_code
        == 422
    )
    with session_factory() as db:
        emit(db, a[1], b[1], "follow", "connection", b[1])
        emit(db, a[1], b[1], "meal_invite", "conversation", "example")
        db.commit()
        assert list(db.scalars(select(Notification.kind))) == ["meal_invite"]


def test_passport_audiences_private_account_and_hide(client, world):
    a, b, c, _ = world
    profile = {
        "visibility": "followers",
        "invite_line": "Let's try noodles",
        "stories": [{"prompt_id": "comfort", "answer": "Soup on rainy days"}],
    }
    own = API + "/auth/food-profile"
    public = S + "/people/" + a[1] + "/food-profile"
    assert client.put(own, headers=a[0], json=profile).status_code == 200
    assert client.get(public, headers=b[0]).json() is None
    follow(client, b, a)
    assert client.get(public, headers=b[0]).json()["stories"][0]["answer"] == "Soup on rainy days"
    assert client.get(public, headers=c[0]).json() is None
    profile["visibility"] = "public"
    client.put(own, headers=a[0], json=profile)
    client.put(S + "/privacy", headers=a[0], json={"is_private": True})
    assert client.get(public, headers=c[0]).json() is None
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    assert client.get(public, headers=b[0]).status_code == 404
    assert client.get(own, headers=a[0]).json()["stories"] == profile["stories"]
    assert client.put(own, headers=a[0], json={"favorite_dish_ids": [-1]}).status_code == 422
    assert (
        client.put(own, headers=a[0], json={"stories": profile["stories"] * 2}).status_code == 422
    )


def test_story_shares_only_authenticated_owners_chosen_text_and_deduplicates(
    client, world, session_factory
):
    a, b, c, _ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    client.put(
        API + "/auth/food-profile",
        headers=a[0],
        json={"stories": [{"prompt_id": "ritual", "answer": "Tea after lunch"}]},
    )
    path = T + f"/conversations/{cid}/food-story"
    body = {"prompt_id": "ritual", "client_key": "share-story-once"}
    first = client.post(path, headers=a[0], json=body)
    assert first.status_code == 200, first.text
    assert client.post(path, headers=a[0], json=body).json() == first.json()
    assert client.post(path, headers=c[0], json=body).status_code == 404
    assert client.post(path, headers=b[0], json=body).status_code == 404
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(Message)) == 1
        assert db.scalar(select(Message.text)) == "A little food ritual of mine\nTea after lunch"


def test_match_moment_requires_actual_match_and_remembers_receipt(client, world):
    a, b, c, _ = world
    setup(client, a)
    setup(client, b)
    cid = match_pair(client, a, b)["conversation_id"]
    path = T + f"/conversations/{cid}/match-moment"
    assert client.get(path, headers=a[0]).json() == {"show": True}
    assert client.post(path, headers=a[0]).json() == {"show": False}
    assert client.get(path, headers=a[0]).json() == {"show": False}
    assert client.get(path, headers=b[0]).json() == {"show": True}
    assert client.get(path, headers=c[0]).status_code == 404


def test_secret_menu_keeps_dish_and_reason_server_side_until_reveal(client, world):
    a, b, c, _ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    dishes = client.get(T + "/matching/catalog", headers=a[0]).json()["dishes"]
    dish_id = dishes[0]["id"]
    path = T + f"/conversations/{cid}/activities"
    created = client.post(
        path,
        headers=a[0],
        json={"category": "play", "template_id": "secret_menu", "client_key": "secret-menu-1"},
    )
    assert created.status_code == 200, created.text
    activity = created.json()["id"]
    answer = path + f"/{activity}/answer"
    first = client.post(answer, headers=a[0], json={"dish_id": dish_id, "answer": "A warm hug"})
    assert first.status_code == 200, first.text
    assert first.json()["answers"] == []
    hidden = client.get(path, headers=b[0])
    assert "A warm hug" not in hidden.text and '"dish_id"' not in hidden.text
    assert (
        client.post(answer, headers=c[0], json={"dish_id": dish_id, "answer": "No"}).status_code
        == 404
    )
    revealed = client.post(answer, headers=b[0], json={"dish_id": dish_id, "answer": "Spicy!"})
    assert revealed.json()["status"] == "revealed"
    assert {a["dish_id"] for a in revealed.json()["answers"]} == {dish_id}
    assert {a["answer"] for a in revealed.json()["answers"]} == {"A warm hug", "Spicy!"}


def completed_meal(client, a, b, monkeypatch):
    friend(client, a, b)
    cid = direct(client, a, b)
    path = T + f"/conversations/{cid}/meals"
    now = int(time.time())
    created = client.post(
        path,
        headers=a[0],
        json={"canteen_id": CANTEEN_ID, "scheduled_at": now + 100, "client_key": "ticket-meal-1"},
    )
    assert created.status_code == 200, created.text
    mid = created.json()["id"]
    assert client.post(path + f"/{mid}/rsvp/accept", headers=b[0]).status_code == 200
    assert client.get(T + "/meal-tickets", headers=a[0]).json()["items"] == []
    monkeypatch.setattr("app.modules.together.meals.time.time", lambda: now + 110)
    for person in (a, b):
        assert (
            client.post(path + f"/{mid}/attendance", headers=person[0], json={}).status_code == 200
        )
    return mid


def test_meal_ticket_requires_attendance_unanimous_consent_and_current_access(
    client,
    world,
    monkeypatch,
    session_factory,
):
    a, b, c, _ = world
    mid = completed_meal(client, a, b, monkeypatch)
    own = T + "/meal-tickets"
    public = own + "?target=" + a[1]
    assert len(client.get(own, headers=a[0]).json()["items"]) == 1
    assert client.get(public, headers=c[0]).json()["items"] == []
    consent = own + f"/{mid}/consent"
    assert client.put(consent, headers=c[0], json={"public": True}).status_code == 404
    for person in (a, b):
        assert client.put(consent, headers=person[0], json={"public": True}).status_code == 200
    assert client.get(public, headers=c[0]).json()["items"][0]["public"]
    client.put(S + "/privacy", headers=b[0], json={"is_private": True})
    assert client.get(public, headers=c[0]).json()["items"] == []
    client.put(consent, headers=b[0], json={"public": False})
    assert not client.get(own, headers=a[0]).json()["items"][0]["public"]
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(CreditLedger)) == 1
    client.post(S + "/restrictions/" + b[1], headers=a[0])
    assert client.get(own, headers=a[0]).json()["items"] == []
    assert client.get(public, headers=b[0]).status_code == 404


def test_our_table_member_admin_vote_and_leave_access(client, world):
    a, b, c, _ = world
    friend(client, a, b)
    group = client.post(
        T + "/groups",
        headers=a[0],
        json={"name": "Soup club", "friends": [b[1]], "client_key": "table-group-1"},
    ).json()["id"]
    path = T + f"/groups/{group}/table"
    assert client.get(path, headers=b[0]).status_code == 404
    client.post(T + f"/groups/{group}/invitations/accept", headers=b[0])
    dish = client.get(T + "/matching/catalog", headers=a[0]).json()["dishes"][0]["id"]
    assert client.put(path, headers=b[0], json={"description": "No"}).status_code == 403
    assert (
        client.put(
            path, headers=a[0], json={"description": "Fridays together", "signature_dish_id": dish}
        ).status_code
        == 200
    )
    suggestion = {
        "kind": "dish",
        "reference_id": dish,
        "note": "For Friday",
        "client_key": "table-dish-1",
    }
    first = client.post(path + "/suggestions", headers=b[0], json=suggestion)
    assert first.status_code == 200, first.text
    sid = first.json()["suggestions"][0]["id"]
    assert (
        len(client.post(path + "/suggestions", headers=b[0], json=suggestion).json()["suggestions"])
        == 1
    )
    vote = path + f"/suggestions/{sid}/vote"
    for _ in range(2):
        assert (
            client.put(vote, headers=a[0], json={"voted": True}).json()["suggestions"][0]["votes"]
            == 1
        )
    assert client.put(vote, headers=c[0], json={"voted": True}).status_code == 404
    assert (
        client.put(vote, headers=a[0], json={"voted": False}).json()["suggestions"][0]["votes"] == 0
    )
    client.post(T + f"/groups/{group}/leave", headers=b[0])
    assert client.get(path, headers=b[0]).status_code == 404
    assert client.put(vote, headers=b[0], json={"voted": True}).status_code == 404


def test_replacing_many_bibi_prompts_within_one_second_leaves_one_active(
    client, world, session_factory, monkeypatch
):
    import uuid

    a, b, *_ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    identifiers = iter(uuid.UUID(int=i) for i in range(1, 11))
    monkeypatch.setattr("app.modules.together.community.uuid.uuid4", lambda: next(identifiers))
    now = int(time.time())
    monkeypatch.setattr("app.modules.together.community.time", SimpleNamespace(time=lambda: now))
    path = T + f"/conversations/{cid}/activities"
    for i in range(10):
        response = client.post(
            path, headers=a[0], json={"category": "ice", "client_key": f"same-second-{i}"}
        )
        assert response.status_code == 200, response.text
    with session_factory() as db:
        active = list(db.scalars(select(Activity).where(Activity.status == "active")))
        assert len(active) == 1
        assert active[0].id == str(uuid.UUID(int=10))


def test_ordinary_chat_does_not_create_a_match_reveal_receipt(client, world, session_factory):
    a, b, *_ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    path = T + f"/conversations/{cid}/match-moment"
    assert client.get(path, headers=a[0]).json() == {"show": False}
    assert client.post(path, headers=a[0]).json() == {"show": False}
    with session_factory() as db:
        assert db.get(MatchReceipt, (cid, a[1])) is None


@pytest.mark.parametrize("value", [True, "991", -1, 2**63])
def test_food_profile_ids_require_valid_strict_integers(client, world, value):
    a, *_ = world
    result = client.put(
        API + "/auth/food-profile", headers=a[0], json={"favorite_dish_ids": [value]}
    )
    assert result.status_code == 422


@pytest.mark.parametrize("field", ["canteen_id", "shop_id", "dish_id"])
def test_meal_reference_ids_reject_sqlite_overflow(client, world, field):
    a, b, *_ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    body = {"client_key": "overflow-meal", "canteen_id": CANTEEN_ID,
            "scheduled_at": int(time.time()) + 3600, field: 2**63}
    result = client.post(T + f"/conversations/{cid}/meals", headers=a[0], json=body)
    assert result.status_code == 422


def test_secret_menu_cancel_and_expiry_never_reveal_partial_answers(client, world, monkeypatch):
    a, b, *_ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    path = T + f"/conversations/{cid}/activities"
    now = int(time.time())
    for index, expired in enumerate((False, True)):
        created = client.post(path, headers=a[0], json={"category": "play",
            "template_id": "secret_menu", "client_key": f"secret-expiry-{index}"}).json()
        answer = path + f"/{created['id']}/answer"
        assert client.post(answer, headers=a[0], json={
            "dish_id": 991, "answer": "This stays secret"}).status_code == 200
        if expired:
            monkeypatch.setattr(
                "app.modules.together.community.time", SimpleNamespace(time=lambda: now + 86401)
            )
        else:
            assert client.post(path + f"/{created['id']}/cancel", headers=b[0]).status_code == 200
        result = client.get(path, headers=b[0])
        assert "This stays secret" not in result.text
        assert client.post(answer, headers=b[0], json={
            "dish_id": 991, "answer": "Too late"}).status_code == 409


def test_late_group_attendee_must_consent_without_extra_group_credit(
    client, world, monkeypatch, session_factory
):
    a, b, c, d = world
    friend(client, a, b)
    friend(client, a, c)
    group = client.post(T + "/groups", headers=a[0], json={
        "name": "Three seats", "friends": [b[1], c[1]], "client_key": "late-ticket-group"
    }).json()["id"]
    for person in (b, c):
        assert client.post(T + f"/groups/{group}/invitations/accept",
                           headers=person[0]).status_code == 200
    path = T + f"/conversations/{group}/meals"
    now = int(time.time())
    mid = client.post(path, headers=a[0], json={
        "canteen_id": CANTEEN_ID, "scheduled_at": now + 100, "client_key": "late-ticket-meal"
    }).json()["id"]
    for person in (b, c):
        assert client.post(path + f"/{mid}/rsvp/accept", headers=person[0]).status_code == 200
    monkeypatch.setattr("app.modules.together.meals.time", SimpleNamespace(time=lambda: now + 110))
    for person in (a, b):
        result = client.post(path + f"/{mid}/attendance", headers=person[0], json={})
        assert result.status_code == 200
    for person in (a, b):
        assert client.put(T + f"/meal-tickets/{mid}/consent", headers=person[0],
                          json={"public": True}).status_code == 200
    public = T + "/meal-tickets?target=" + a[1]
    assert len(client.get(public, headers=d[0]).json()["items"]) == 1
    assert client.post(path + f"/{mid}/attendance", headers=c[0], json={}).status_code == 200
    assert client.get(public, headers=d[0]).json()["items"] == []
    assert client.put(T + f"/meal-tickets/{mid}/consent", headers=c[0],
                      json={"public": True}).status_code == 200
    assert len(client.get(public, headers=d[0]).json()["items"][0]["attendees"]) == 3
    with session_factory() as db:
        ledger = db.get(CreditLedger, (mid, "group:" + group))
        assert ledger.credited == 1 and set(ledger.attendees) == {a[1], b[1], c[1]}
    client.put(S + "/privacy", headers=c[0], json={"is_private": True})
    assert client.get(public, headers=d[0]).json()["items"] == []


def test_unavailable_passport_favorites_can_be_cleared_without_erasing_stories(
    client, world, session_factory
):
    a, *_ = world
    path = API + "/auth/food-profile"
    body = {"favorite_dish_ids": [991], "stories": [{"prompt_id": "comfort", "answer": "Soup"}]}
    assert client.put(path, headers=a[0], json=body).status_code == 200
    with session_factory() as db:
        db.get(Dish, 991).available = False
        db.commit()
    assert client.get(path, headers=a[0]).json()["favorite_dish_ids"] == [991]
    assert client.put(path, headers=a[0], json=body).status_code == 422
    body["favorite_dish_ids"] = []
    saved = client.put(path, headers=a[0], json=body)
    assert saved.status_code == 200
    assert saved.json()["stories"] == body["stories"]


def test_generic_play_prompt_never_randomly_requires_a_secret_menu_dish(client, world, monkeypatch):
    a, b, *_ = world
    friend(client, a, b)
    cid = direct(client, a, b)
    monkeypatch.setattr("secrets.choice", lambda choices: choices[-1])
    path = T + f"/conversations/{cid}/activities"
    activity = client.post(path, headers=a[0], json={
        "category": "play", "client_key": "ordinary-text-play"
    }).json()
    assert activity["template"]["id"] != "secret_menu"
    result = client.post(path + f"/{activity['id']}/answer", headers=a[0],
                         json={"answer": "Noodles"})
    assert result.status_code == 200 and result.json()["answers"] == []
