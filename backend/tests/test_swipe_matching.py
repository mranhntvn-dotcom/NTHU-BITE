"""Dating consent, reciprocal transitions and meal-date authorization regressions."""

import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
import test_accounts_together_reform as reform
from sqlalchemy import func, select
from v2_support import CANTEEN_ID, sample_photo

from app.modules.social.models import Follow, Restriction
from app.modules.together.community_models import (
    Conversation,
    Meal,
    Swipe,
    SwipePair,
)
from app.modules.together.ranking import (
    compatibility,
    diverse_order,
    food_vector,
    interval_overlap,
    reciprocal_food,
)

world = reform.world
T = reform.T
API = reform.API


def ready(client, person, **settings):
    reform.setup(client, person, photo_base64=sample_photo())
    reform.enable_discovery(client, person, **settings)


def cards(client, person, **params):
    r = client.get(T + "/matching/candidates", headers=person[0], params=params)
    assert r.status_code == 200, r.text
    return r.json()


def test_new_profiles_do_not_imply_discovery_or_photo_consent(client, world):
    a, b, outsider, _ = world
    photo = reform.setup(client, a, photo_base64=sample_photo())["photo_path"]
    ready(client, b)
    assert client.get(T + "/matching/discovery", headers=a[0]).json()["enabled"] is False
    assert cards(client, b)["items"] == []
    assert client.get(API + photo, headers=b[0]).status_code == 404
    reform.enable_discovery(client, a)
    found = cards(client, b)["items"][0]
    assert found["user_id"] == a[1]
    assert not {"birth_date", "gender", "preferred_gender", "budget", "meal_slots"} & found.keys()
    assert client.get(API + photo, headers=b[0]).status_code == 200
    assert client.get(API + photo, headers=outsider[0]).status_code == 404
    assert (
        client.put(T + "/matching/discovery", headers=a[0], json={"enabled": False}).status_code
        == 200
    )
    assert client.get(API + photo, headers=b[0]).status_code == 404
    assert cards(client, b)["items"] == []


def test_like_is_private_pass_is_final_and_cursor_is_viewer_bound(client, world):
    a, b, c, d = world
    for person in world:
        ready(client, person)
    first = cards(client, a, limit=1)
    again = cards(client, a, cursor=first["next_cursor"], limit=1)
    assert first["items"][0]["user_id"] != again["items"][0]["user_id"]
    assert (
        client.get(
            T + "/matching/candidates",
            headers=b[0],
            params={
                "cursor": first["next_cursor"],
            },
        ).status_code
        == 410
    )
    assert client.get(T + "/matching/candidates?cursor=broken", headers=a[0]).status_code == 422
    result = reform.like(client, a, b)
    assert result == {"status": "saved", "conversation_id": None}
    assert client.get(T + "/matching/matches", headers=b[0]).json()["items"] == []
    assert client.get(T + "/conversations", headers=b[0]).json() == []
    assert not any(
        item["kind"] == "match"
        for item in client.get(
            API + "/notifications",
            headers=b[0],
        ).json()["items"]
    )
    body = {"target_id": c[1], "decision": "pass", "client_key": "pass-one-profile"}
    assert client.post(T + "/matching/swipes", headers=a[0], json=body).status_code == 200
    assert (
        client.post(
            T + "/matching/swipes",
            headers=a[0],
            json={
                **body,
                "decision": "like",
            },
        ).status_code
        == 409
    )
    assert (
        client.post(
            T + "/matching/swipes",
            headers=a[0],
            json={
                **body,
                "target_id": d[1],
            },
        ).status_code
        == 409
    )
    assert {item["user_id"] for item in cards(client, a)["items"]} == {d[1]}


def test_opposite_simultaneous_likes_create_one_match_and_two_notifications(
    client,
    world,
    session_factory,
):
    a, b, *_ = world
    ready(client, a)
    ready(client, b)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda pair: reform.like(client, *pair), [(a, b), (b, a)]))
    assert sorted(result["status"] for result in results) == ["matched", "saved"]
    cid = next(result["conversation_id"] for result in results if result["status"] == "matched")
    assert reform.like(client, a, b)["conversation_id"] == cid
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(SwipePair)) == 1
        assert db.scalar(select(func.count()).select_from(Conversation)) == 1
        assert db.scalar(select(func.count()).select_from(Swipe)) == 2
        assert db.scalar(select(func.count()).select_from(Follow)) == 0
    for person in (a, b):
        assert len(client.get(API + "/notifications", headers=person[0]).json()["items"]) == 1


def test_unmatch_cancels_date_and_denies_old_chat_without_social_side_effects(
    client,
    world,
    session_factory,
):
    a, b, outsider, _ = world
    ready(client, a)
    ready(client, b)
    cid = reform.match_pair(client, a, b)["conversation_id"]
    path = T + "/conversations/" + cid
    chat = client.get(path, headers=a[0]).json()
    mid = chat["swipe_match_id"]
    photo = chat["matching_card"]["photo_path"]
    plan = {
        "client_key": "future-meal-date",
        "canteen_id": CANTEEN_ID,
        "scheduled_at": int(time.time()) + 3600,
        "timezone": "Asia/Taipei",
        "note": "Lunch?",
    }
    r = client.post(path + "/meals", headers=a[0], json=plan)
    assert r.status_code == 200, r.text
    meal = r.json()
    reform.friend(client, a, b)
    with session_factory() as db:
        follows = db.scalar(select(func.count()).select_from(Follow))
    assert (
        client.post(T + f"/matching/matches/{mid}/unmatch", headers=outsider[0]).status_code == 404
    )
    for person in (a, a, b):
        assert (
            client.post(T + f"/matching/matches/{mid}/unmatch", headers=person[0]).status_code
            == 200
        )
    for person in (a, b):
        for suffix in ("", "/messages", "/meals", "/match-moment"):
            assert client.get(path + suffix, headers=person[0]).status_code == 404
        assert client.get(T + "/matching/matches", headers=person[0]).json()["items"] == []
        assert cards(client, person)["items"] == []
    assert client.get(API + photo, headers=a[0]).status_code == 404
    assert (
        client.post(
            path + "/messages",
            headers=a[0],
            json={
                "text": "No access",
                "client_key": "closed-message",
            },
        ).status_code
        == 404
    )
    with session_factory() as db:
        assert db.get(Meal, meal["id"]).status == "cancelled"
        assert db.scalar(select(func.count()).select_from(Follow)) == follows
        assert db.scalar(select(func.count()).select_from(Restriction)) == 0
    # A deliberate Social conversation uses a new ID, never reopens the dated chat.
    assert reform.direct(client, a, b) != cid
    assert client.get(API + photo, headers=a[0]).status_code == 404


def test_meal_date_requires_acceptance_and_both_actual_attendances(
    client,
    world,
    monkeypatch,
    session_factory,
):
    a, b, outsider, _ = world
    ready(client, a)
    ready(client, b)
    cid = reform.match_pair(client, a, b)["conversation_id"]
    path = T + f"/conversations/{cid}/meals"
    now = int(time.time())
    r = client.post(
        path,
        headers=a[0],
        json={
            "client_key": "date-plan-unique",
            "canteen_id": CANTEEN_ID,
            "scheduled_at": now + 3600,
            "timezone": "Asia/Taipei",
            "note": "Our lunch date",
        },
    )
    assert r.status_code == 200, r.text
    meal = r.json()
    assert meal["status"] == "pending"
    assert client.post(path + f"/{meal['id']}/rsvp/accept", headers=outsider[0]).status_code == 404
    r = client.post(path + f"/{meal['id']}/rsvp/accept", headers=b[0])
    assert r.json()["status"] == "confirmed"
    monkeypatch.setattr("app.modules.together.meals.time", SimpleNamespace(time=lambda: now + 3601))
    endpoint = path + f"/{meal['id']}/attendance"
    assert client.post(endpoint, headers=a[0], json={}).json()["status"] != "completed"
    assert client.post(endpoint, headers=b[0], json={}).json()["status"] == "completed"
    assert client.post(endpoint, headers=b[0], json={}).json()["status"] == "completed"
    with session_factory() as db:
        assert db.get(Meal, meal["id"]).status == "completed"


def test_pause_stale_cards_and_restriction_invalidate_pending_like(client, world, session_factory):
    a, b, *_ = world
    ready(client, a)
    ready(client, b)
    assert cards(client, a)["items"]
    client.put(T + "/matching/discovery", headers=b[0], json={"enabled": False})
    assert (
        client.post(
            T + "/matching/swipes",
            headers=a[0],
            json={
                "target_id": b[1],
                "decision": "like",
                "client_key": "stale-card-like",
            },
        ).status_code
        == 404
    )
    reform.enable_discovery(client, b)
    reform.like(client, a, b)
    assert client.post(reform.S + "/restrictions/" + b[1], headers=a[0]).status_code == 204
    with session_factory() as db:
        assert db.get(Swipe, (a[1], b[1])).invalidated is True


@pytest.mark.parametrize(
    "body",
    [
        {"enabled": "true"},
        {"enabled": True, "budget": [100, 50]},
        {"enabled": True, "budget": [True, 100]},
        {"enabled": True, "meal_slots": [21]},
        {"enabled": True, "intent": "invented"},
        {"enabled": True, "actor_id": "claimed"},
    ],
)
def test_discovery_validation(client, world, body):
    assert client.put(T + "/matching/discovery", headers=world[0][0], json=body).status_code == 422


def test_reciprocal_ranking_symmetry_sparse_confidence_and_selection_stuffing():
    first = {("dish_ids", "1"), ("tags", "noodles")}
    many = first | {("dish_ids", str(i)) for i in range(2, 100)}
    frequency = Counter(first | many)
    same = reciprocal_food(first, first, frequency, 10)
    assert 0.25 < same < 1
    assert same > reciprocal_food(first, many, frequency, 10)
    assert reciprocal_food(first, many, frequency, 10) == reciprocal_food(
        many, first, frequency, 10
    )
    assert reciprocal_food(set(), set(), frequency, 10) == 0.25


def test_ranking_known_schedule_budget_intent_and_stable_diversification():
    settings = {"meal_slots": [1, 4], "budget": [50, 150], "intent": "long_term"}
    opposite = {"meal_slots": [8], "budget": [300, 500], "intent": "casual"}
    unknown = {"meal_slots": [], "budget": None, "intent": "open"}
    food = {("dish_ids", "1")}
    frequency = Counter(food)
    same = compatibility(food, food, settings, settings, frequency, 10)
    assert same > compatibility(food, food, settings, unknown, frequency, 10)
    assert same > compatibility(food, food, settings, opposite, frequency, 10)
    assert interval_overlap([50, 50], [50, 50]) == 1
    assert interval_overlap([50, 100], [200, 300]) == 0
    catalog = {"dishes": [{"id": 1, "tags": ["noodles"]}, {"id": 2, "tags": ["rice"]}]}
    own = {"dish_ids": [1], "tags": []}
    assert ("tags", "noodles") in food_vector(own, catalog)
    pool = [(str(i), own if i < 6 else {"dish_ids": [2]}, settings) for i in range(8)]
    result = diverse_order((own, settings), pool, catalog)
    assert set(result) == {str(i) for i in range(8)} and len(result) == 8
    assert result == diverse_order((own, settings), list(reversed(pool)), catalog)
