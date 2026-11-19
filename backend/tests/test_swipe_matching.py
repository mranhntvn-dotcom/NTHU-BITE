"""Dating writes retire while historical data and ranking remain intact."""

from collections import Counter
from uuid import uuid4

import pytest
import test_accounts_together_reform as reform
from sqlalchemy import func, select

from app.modules.together.community_models import (
    Conversation,
    MatchConnection,
    MatchQueue,
    Member,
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


def historical_match(session_factory, first, second):
    """Seed an existing dating chat without calling retired writes."""
    cid, mid = str(uuid4()), str(uuid4())
    a, b = sorted((first[1], second[1]))
    with session_factory() as db:
        db.add(Conversation(id=cid, kind="direct", owner_id=a, pair_key=a + ":" + b,
                            status="active", created_at=1))
        db.flush()
        db.add(MatchConnection(id=mid, first_id=a, second_id=b, conversation_id=cid,
                               status="active", common=[], created_at=1))
        db.flush()
        db.add(SwipePair(first_id=a, second_id=b, connection_id=mid))
        for uid in (a, b):
            db.add(Member(conversation_id=cid, user_id=uid, role="member", joined_at=1))
        db.commit()
    return cid, mid


@pytest.mark.parametrize("method,path", [
    ("PUT", "/discovery"), ("POST", "/swipes"), ("POST", "/matches/{mid}/unmatch"),
    ("PUT", "/profile"), ("POST", "/queue"), ("DELETE", "/queue"),
])
def test_retired_dating_writes_preserve_history(client, world, session_factory, method, path):
    a, b, *_ = world
    cid, mid = historical_match(session_factory, a, b)
    with session_factory() as db:
        db.add(MatchQueue(user_id=a[1], joined_at=1, expires_at=2))
        db.commit()
    response = client.request(method, T + "/matching" + path.format(mid=mid), headers=a[0])
    assert response.status_code == 410, response.text
    with session_factory() as db:
        assert db.get(Conversation, cid).status == "active"
        assert db.get(MatchConnection, mid).status == "active"
        assert db.get(SwipePair, tuple(sorted((a[1], b[1])))).ended_at is None
        assert db.get(MatchQueue, a[1]) is not None
        assert db.scalar(select(func.count()).select_from(Swipe)) == 0


@pytest.mark.parametrize("suffix,body", [
    ("", {"canteen_id": 701, "scheduled_at": 2000000000, "client_key": "retired-meal"}),
    ("/{meal}/rsvp/accept", None), ("/{meal}/rsvp/decline", None),
    ("/{meal}/rsvp/cancel", None), ("/{meal}/attendance", {}),
])
def test_retired_meal_dates_preserve_history(client, world, session_factory, suffix, body):
    from v2_support import CANTEEN_ID

    from app.modules.together.community_models import Attendance, Meal

    a, b, outsider, _ = world
    cid, _ = historical_match(session_factory, a, b)
    meal_id = str(uuid4())
    with session_factory() as db:
        db.add(Meal(id=meal_id, conversation_id=cid, creator_id=a[1], client_key="old-date",
                    status="confirmed", canteen_id=CANTEEN_ID, scheduled_at=2000000000,
                    timezone="Asia/Taipei", note="Historical date", created_at=1))
        db.flush()
        for person in (a, b):
            db.add(Attendance(meal_id=meal_id, user_id=person[1], rsvp="accepted"))
        db.commit()
    path = T + f"/conversations/{cid}/meals" + suffix.format(meal=meal_id)
    assert client.post(path, headers=a[0], json=body).status_code == 410
    assert client.post(path, headers=outsider[0], json=body).status_code == 404
    assert client.get(T + f"/conversations/{cid}/meals", headers=a[0]).status_code == 200
    with session_factory() as db:
        assert db.get(Meal, meal_id).status == "confirmed"
        assert db.get(Attendance, (meal_id, a[1])).confirmed_at is None
        assert db.scalar(select(func.count()).select_from(Meal)) == 1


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
