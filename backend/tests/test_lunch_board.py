"""Lunch Board feed: tabs keep audience rules, cursor paging, pulse and verdicts."""

import pytest
from test_connections import SOCIAL, people  # noqa: F401  (pytest fixture)
from v2_support import CANTEEN_ID

from app.modules.food.models import Dish


def ask(client, who, text, visibility="public", **extra):
    body = {"purpose": "question", "caption": text, "visibility": visibility, **extra}
    r = client.post(SOCIAL + "/posts", headers=who[0], json=body)
    assert r.status_code == 201, r.text
    return r.json()


def captions(client, who, tab="for_you", **params):
    r = client.get(SOCIAL + "/feed", headers=who[0], params={"tab": tab, **params})
    assert r.status_code == 200, r.text
    return [p["caption"] for p in r.json()["items"]], r.json()["next_cursor"]


def test_tabs_respect_audiences(client, people):  # noqa: F811
    me, friend, stranger, _ = people
    client.post(SOCIAL + f"/friends/{friend[1]}/request", headers=me[0])
    client.post(SOCIAL + f"/friends/{me[1]}/accept", headers=friend[0])
    ask(client, friend, "friend public")
    ask(client, friend, "friend only", "friends")
    ask(client, friend, "friend private", "private")
    ask(client, stranger, "stranger public")
    ask(client, stranger, "stranger friends", "friends")
    ask(client, me, "my private", "private")
    for_you, _ = captions(client, me)
    assert set(for_you) == {"friend public", "friend only", "stranger public", "my private"}
    friends, _ = captions(client, me, "friends")
    assert set(friends) == {"friend public", "friend only"}
    outsider, _ = captions(client, stranger)
    assert "friend only" not in outsider and "my private" not in outsider


def test_cursor_paging_is_stable(client, people):  # noqa: F811
    me = people[0]
    for index in range(5):
        ask(client, me, f"q{index}")
    seen, cursor = captions(client, me, limit=2)
    while cursor:
        page, cursor = captions(client, me, limit=2, before=cursor)
        seen += page
    assert sorted(seen) == [f"q{i}" for i in range(5)] and len(set(seen)) == 5
    r = client.get(SOCIAL + "/feed", headers=me[0], params={"before": "nonsense"})
    assert r.status_code == 422


@pytest.mark.parametrize("stamp", [str(2**63), str(-(2**63) - 1)])
def test_cursor_timestamp_cannot_overflow_sqlite(client, headers, stamp):
    response = client.get(
        SOCIAL + "/feed", headers=headers,
        params={"before": f"{stamp}:00000000-0000-0000-0000-000000000001"},
    )
    assert response.status_code == 422


def test_pulse_counts_newer_posts_from_others(client, people):  # noqa: F811
    me, other, _, _ = people
    since = ask(client, me, "mine")["created_at"] - 1
    ask(client, other, "theirs")
    ask(client, other, "hidden", "private")
    r = client.get(SOCIAL + "/feed/pulse", headers=me[0], params={"since": since})
    assert r.status_code == 200 and r.json() == {"count": 1}


def test_verdict_needs_a_reference_and_shows_dish(client, people, session_factory):  # noqa: F811
    me = people[0]
    bad = {"purpose": "question", "caption": "how?", "verdict": "worth_it"}
    assert client.post(SOCIAL + "/posts", headers=me[0], json=bad).status_code == 422
    with session_factory() as db:
        dish = Dish(
            canteen_id=CANTEEN_ID,
            name="Braised pork rice",
            price_twd=75,
            diet="omnivore",
            source="synthetic fixture",
            is_demo=True,
        )
        db.add(dish)
        db.commit()
        db.refresh(dish)
    post = ask(
        client, me, "is it good?", dish_id=dish.id, canteen_id=dish.canteen_id, verdict="worth_it"
    )
    assert post["verdict"] == "worth_it"
    assert post["dish_name"] == dish.name and post["dish_price_twd"] == dish.price_twd
