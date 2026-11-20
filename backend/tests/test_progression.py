"""Progression service and authenticated integration invariants."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select

from app.modules.food.models import Canteen, Dish

TAIPEI = ZoneInfo("Asia/Taipei")


def stamp(day, hour=12):
    return int(datetime(2026, 11, day, hour, tzinfo=TAIPEI).timestamp())


@pytest.fixture
def menu(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=900, name="Test hall", area="Campus", source="test", is_demo=True))
        db.flush()
        db.add_all(
            [
                Dish(
                    id=9000 + i,
                    canteen_id=900,
                    name=f"Meal {i}",
                    price_twd=80,
                    diet="omnivore",
                    source="test",
                    is_demo=True,
                )
                for i in range(35)
            ]
        )
        db.commit()


def meal(db, uid, index, at, dish=9000):
    from app.modules.club.models import MealLog

    db.add(
        MealLog(
            id=f"{uid}-{index}",
            user_id=uid,
            client_key=f"meal-{index}",
            dish_id=dish,
            meal_date="2026-11-01",
            actual_spend_twd=None,
            snapshot={
                "dish_id": dish,
                "dish_name": "Meal",
                "canteen_id": 900,
                "canteen_name": "Test hall",
                "price_twd": 80,
                "calories_kcal": None,
            },
            created_at=at,
        )
    )
    db.flush()


def test_curve():
    from app.modules.progression.rules import level_for_xp, xp_to_level

    for level in (1, 2, 3, 5, 10, 20, 50):
        xp = 25 * level * (level - 1)
        assert xp_to_level(level) == xp
        assert level_for_xp(xp) == level
        if level > 1:
            assert level_for_xp(xp - 1) == level - 1
    assert level_for_xp(10**12) == 50


def test_ledger_caps_idempotency_and_taipei_days(session_factory, account, menu):
    from app.modules.progression.models import Ledger
    from app.modules.progression.service import synchronize

    uid = account["user"]["id"]
    with session_factory() as db:
        for i in range(6):
            meal(db, uid, i, stamp(10, 23))
        meal(db, uid, 6, stamp(11, 0))
        synchronize(db, uid, now=stamp(11))
        first = [(r.kind, r.ref, r.xp, r.coins) for r in db.scalars(select(Ledger))]
        synchronize(db, uid, now=stamp(11))
        assert first == [(r.kind, r.ref, r.xp, r.coins) for r in db.scalars(select(Ledger))]
        rows = list(db.scalars(select(Ledger).where(Ledger.kind == "meal")))
        assert len(rows) == 7
        assert sum(r.xp for r in rows) == 40
        db.commit()


def test_self_reports_never_unlock_epic_or_gold(session_factory, account, menu):
    from app.modules.progression.service import collection, stamps, synchronize

    uid = account["user"]["id"]
    with session_factory() as db:
        for i in range(30):
            meal(db, uid, i, stamp(1 + i // 3), 9000 + i)
        synchronize(db, uid, now=stamp(12))
        assert all(r["tier"] != "gold" for r in stamps(db, uid)["dishes"])
        assert all(
            not r["unlocked"]
            for r in collection(db, uid)["items"]
            if r["rarity"] in ("Epic", "Legendary")
        )


def test_quests_are_stable_and_claims_enforced(client, headers):
    first = client.get("/api/v1/progress/quests", headers=headers)
    assert first.status_code == 200
    value = first.json()
    assert value == client.get("/api/v1/progress/quests", headers=headers).json()
    assert len(value["daily"]) == len(value["weekly"]) == 3
    identifier = value["daily"][0]["id"]
    assert (
        client.post(f"/api/v1/progress/quests/{identifier}/claim", headers=headers).status_code
        == 409
    )
    assert client.post("/api/v1/progress/quests/unknown/claim", headers=headers).status_code == 404


def test_visibility_and_blocks(client, headers, account, session_factory):
    from app.modules.social.models import Block

    second = client.post(
        "/api/v1/auth/register",
        json={"username": "progressother", "password": "synthetic-password"},
    ).json()
    other = {"Authorization": f"Bearer {second['access_token']}"}
    uid = account["user"]["id"]
    flags = {
        "show_level": False,
        "show_collection": False,
        "show_stamps": False,
        "show_badges": False,
        "show_streaks": False,
        "leaderboard_opt_in": False,
    }
    assert client.put("/api/v1/progress/visibility", headers=headers, json=flags).status_code == 200
    assert client.get(f"/api/v1/progress/users/{uid}/public", headers=other).json() == {}
    with session_factory() as db:
        db.add(Block(owner_id=uid, target_id=second["user"]["id"]))
        db.commit()
    assert client.get(f"/api/v1/progress/users/{uid}/public", headers=other).status_code == 404


def test_locked_appearance_and_saved_outfits(client, headers):
    from app.modules.club.avatar_catalog import default_value

    value = default_value()
    value.pop("model_id")
    value["body"].pop("height")
    value["clothing"]["top"] = {"item": "hoodie", "color": "night_market_neon"}
    value["revision"] = 0
    for path in ("avatar", "character"):
        result = client.put(f"/api/v1/club/{path}", headers=headers, json=value)
        assert result.status_code == 422
        assert result.json()["error"]["message"].startswith("This item is locked. ")
    from app.modules.club.avatar_catalog import default_outfit

    outfit = default_outfit()
    outfit["clothing"]["top"] = value["clothing"]["top"]
    result = client.put(
        "/api/v1/club/outfits/1", headers=headers, json={"name": "Locked", "outfit": outfit}
    )
    assert result.status_code == 422
    assert result.json()["error"]["message"].startswith("This item is locked. ")


def test_shop_retries_and_non_sale(client, headers, account, session_factory):
    from app.modules.progression.service import grant

    uid = account["user"]["id"]
    with session_factory() as db:
        grant(db, uid, "test", "coins", 0, coins=500)
        db.commit()
    items = client.get("/api/v1/progress/collection", headers=headers).json()["items"]
    # The shop rotates daily, so buy something from today's list, never a fixed catalog entry.
    today = client.get("/api/v1/progress/shop", headers=headers).json()["items"]
    shop = min(today, key=lambda i: i["price_coins"])
    result = client.post(f"/api/v1/progress/shop/{shop['key']}/buy", headers=headers)
    assert result.status_code == 200
    assert result.json()["coins_left"] == 500 - shop["price_coins"]
    assert (
        client.post(f"/api/v1/progress/shop/{shop['key']}/buy", headers=headers).status_code == 409
    )
    epic = next(i for i in items if i["rarity"] == "epic" and i["rule"]["kind"] != "shop")
    assert (
        client.post(f"/api/v1/progress/shop/{epic['key']}/buy", headers=headers).status_code == 422
    )
    assert client.post("/api/v1/progress/shop/missing/buy", headers=headers).status_code == 404


def post(db, uid, index, at, *, photo=False, dish=9000, captured=True):
    from app.modules.capture.models import CaptureTicket
    from app.modules.social.models import Post

    identifier = f"post-{uid[:8]}-{index}"
    db.add(
        Post(
            id=identifier,
            owner_id=uid,
            caption="Food",
            media_key="test.jpg" if photo else "",
            dish_id=dish,
            canteen_id=900,
            visibility="private",
            created_at=at,
            purpose="blog",
        )
    )
    if photo and captured:
        db.add(
            CaptureTicket(
                id=f"ticket-{uid[:8]}-{index}",
                user_id=uid,
                purpose="blog",
                expires_at=at + 600,
                target_id=identifier,
            )
        )
    db.flush()
    return identifier


def test_photo_matching_gold_and_social_cap(session_factory, account, menu):
    from app.modules.club.models import MealLog
    from app.modules.progression.models import Ledger
    from app.modules.progression.service import facts, synchronize

    uid = account["user"]["id"]
    with session_factory() as db:
        for i in range(4):
            meal(db, uid, i, stamp(10), 9000 + i)
            db.get(MealLog, f"{uid}-{i}").meal_date = "2026-11-10"
        post(db, uid, 1, stamp(10), photo=True)
        post(db, uid, 2, stamp(10), photo=True, dish=9001, captured=False)
        post(db, uid, 3, stamp(11), photo=True, dish=9002)
        post(db, uid, 4, stamp(10))
        synchronize(db, uid, now=stamp(11, 13))
        rows = list(db.scalars(select(Ledger).where(Ledger.user_id == uid)))
        assert sum(r.xp for r in rows if r.kind == "photo") == 15
        assert sum(r.xp for r in rows if r.kind == "post") == 15  # two Taipei days
        assert facts(db, uid)["gold"] == 2  # one dish and one venue
        count = len(rows)
        synchronize(db, uid, now=stamp(11, 13))
        assert len(list(db.scalars(select(Ledger)))) == count


def test_quest_rewards_without_notifications(session_factory, account, menu):
    from app.modules.notifications.models import Notification
    from app.modules.progression import quests, service
    from app.modules.progression.models import Ledger

    uid = account["user"]["id"]
    with session_factory() as db:
        for i in range(6):
            meal(db, uid, i, stamp(10, 12), 9000 + i)
            post(db, uid, i, stamp(10, 13), photo=True, dish=9000 + i)
        from app.modules.club.models import MealLog

        for row in db.scalars(select(MealLog)):
            row.meal_date = "2026-11-10"
        service.synchronize(db, uid, now=stamp(10, 14))
        completed = [
            q
            for q in quests.quests(db, uid, now=stamp(10, 14))["daily"]
            if q["status"] == "completed"
        ]
        assert completed
        before = service.balances(db, uid)
        result = quests.claim(db, uid, completed[0]["id"], now=stamp(10, 14))
        assert result["granted"] == {"xp": 30, "coins": 10}
        assert service.balances(db, uid)[0] == before[0] + 30
        with pytest.raises(Exception) as error:
            quests.claim(db, uid, completed[0]["id"], now=stamp(10, 14))
        assert error.value.status_code == 409
        service.synchronize(db, uid, now=stamp(11))
        for quest in completed:
            assert (
                db.scalar(select(Ledger).where(Ledger.kind == "quest", Ledger.ref == quest["id"]))
                is not None
            )
        assert db.scalar(select(Ledger).where(Ledger.user_id == uid, Ledger.kind == "level"))
        assert not list(db.scalars(select(Notification).where(Notification.recipient_id == uid)))


def test_claim_records_unsettled_quest_without_notification(session_factory, account):
    from app.modules.notifications.models import Notification
    from app.modules.progression import quests, service

    uid = account["user"]["id"]
    now = stamp(10, 13)
    with session_factory() as db:
        for kind, ref in (
            ("meal", "lunch"),
            ("stamp", "dish/1"),
            ("post", "story"),
            ("plan", "tomorrow"),
            ("photo", "lunch"),
        ):
            service.grant(db, uid, kind, ref, 0, at=stamp(10))
        daily = quests.quests(db, uid, now)["daily"]
        completed = next(q for q in daily if q["status"] == "completed")
        assert quests.claim(db, uid, completed["id"], now)["quest"]["status"] == "claimed"
        db.flush()
        assert not list(db.scalars(select(Notification).where(Notification.recipient_id == uid)))


def test_leaderboards_scopes_periods_and_hidden_frame(client, headers, account, session_factory):
    from app.modules.club.models import ClubPreference
    from app.modules.progression import service
    from app.modules.social.models import Follow

    viewer = account["user"]["id"]
    peers = []
    for index in range(3):
        result = client.post(
            "/api/v1/auth/register",
            json={"username": f"rankpeer{index}", "password": "synthetic-password"},
        ).json()
        peers.append(result["user"]["id"])
    with session_factory() as db:
        for uid, faculty, opt in [
            (viewer, "Engineering", True),
            (peers[0], "Engineering", True),
            (peers[1], "Arts", True),
            (peers[2], "Engineering", False),
        ]:
            db.add(ClubPreference(user_id=uid, faculty=faculty, leaderboard_opt_in=opt))
        db.flush()
        for i, uid in enumerate(peers):
            service.grant(db, uid, "test", "old", 1000 * (i + 1), at=stamp(1) - 40 * 86400)
            service.grant(db, uid, "test", "current", 100, at=service.now_seconds())
        for uid in (peers[0], peers[2]):
            db.add_all(
                [
                    Follow(owner_id=viewer, target_id=uid, status="active"),
                    Follow(owner_id=uid, target_id=viewer, status="active"),
                ]
            )
        service.save_visibility(db, peers[0], {"show_collection": False})
        db.commit()

    def board(scope, period="all"):
        response = client.get(
            f"/api/v1/progress/leaderboard?scope={scope}&period={period}", headers=headers
        )
        assert response.status_code == 200, response.text
        return response.json()

    assert {r["user_id"] for r in board("faculty")["items"]} == {viewer, peers[0]}
    assert {r["user_id"] for r in board("campus")["items"]} == {viewer, peers[0], peers[1]}
    friends = board("friends")
    assert {r["user_id"] for r in friends["items"]} == {viewer, peers[0], peers[2]}
    assert next(r for r in friends["items"] if r["user_id"] == peers[0])["frame"] is None
    assert friends["self_rank"] == 3
    assert (
        next(r for r in board("campus", "season")["items"] if r["user_id"] == peers[0])["xp"] == 100
    )


def test_pair_streak_uses_distinct_verified_days():
    from types import SimpleNamespace

    from app.modules.progression.service import pair_runs

    def event(day, hour):
        return SimpleNamespace(
            kind="pair", occurred_at=stamp(day, hour), data={"pair": "a:b", "recovery": False}
        )

    run = pair_runs([event(d, h) for d in range(1, 15) for h in (10, 14, 18)])["a:b"]
    assert run["peak"] == 14
    assert set(run["crossings"]) == {3, 7, 14}
    reset = pair_runs([event(1, 12), event(2, 12), event(10, 12)])["a:b"]
    assert reset["current"] == 1


def test_notifications_seen_and_visibility_validation(client, headers, account, session_factory):
    from app.modules.notifications.models import Notification
    from app.modules.progression.service import grant, update_unlocks

    uid = account["user"]["id"]
    with session_factory() as db:
        grant(db, uid, "test", "level", 1000)
        update_unlocks(db, uid, stamp(12))
        db.commit()
        assert not list(db.scalars(select(Notification).where(Notification.recipient_id == uid)))
    receipt = client.get("/api/v1/progress/me", headers=headers).json()
    assert receipt["unseen_unlocks"]
    keys = [r["key"] for r in receipt["unseen_unlocks"]]
    assert (
        client.post("/api/v1/progress/me/seen", headers=headers, json={"keys": keys}).status_code
        == 204
    )
    assert client.get("/api/v1/progress/me", headers=headers).json()["unseen_unlocks"] == []
    notifications = client.get("/api/v1/notifications", headers=headers).json()["items"]
    assert notifications == []
    for invalid in ({"show_level": None}, {"show_level": "false"}, {"calories": True}):
        assert (
            client.put("/api/v1/progress/visibility", headers=headers, json=invalid).status_code
            == 422
        )


def test_month_and_monday_boundaries():
    from datetime import date

    from app.modules.progression.quests import bounds

    start, end = bounds(date(2026, 11, 15), "weekly")
    assert local(start) == "2026-11-09T00:00:00+08:00"
    assert local(end) == "2026-11-16T00:00:00+08:00"
    _, end = bounds(date(2026, 12, 31), "daily")
    assert local(end) == "2027-01-01T00:00:00+08:00"


def local(at):
    return datetime.fromtimestamp(at, TAIPEI).isoformat()


def test_concurrent_purchase_never_double_spends(session_factory, account):
    from concurrent.futures import ThreadPoolExecutor

    from fastapi import HTTPException

    from app.modules.progression import rules
    from app.modules.progression.service import balances, buy, grant, shop_keys

    uid = account["user"]["id"]
    key = shop_keys()[1][0]
    price = rules.UNLOCKS[key][5]
    with session_factory() as db:
        grant(db, uid, "test", "seed", 0, coins=price + 50)
        db.commit()

    def purchase():
        with session_factory() as db:
            db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            try:
                result = buy(db, uid, key)
                db.commit()
                return result["coins_left"]
            except HTTPException as error:
                db.rollback()
                return error.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: purchase(), range(2))) == [50, 409]
    with session_factory() as db:
        assert balances(db, uid) == (0, 50)


def test_attendance_requires_two_confirmed_participants(session_factory, account, menu, client):
    from app.modules.progression.models import Ledger
    from app.modules.progression.service import facts, synchronize
    from app.modules.together.community_models import Attendance, Conversation, Meal

    uid = account["user"]["id"]
    peer = client.post(
        "/api/v1/auth/register",
        json={"username": "attendancepeer", "password": "synthetic-password"},
    ).json()["user"]["id"]
    with session_factory() as db:
        db.add(
            Conversation(
                id="progress-room",
                kind="direct",
                name="",
                pair_key=None,
                owner_id=uid,
                status="active",
                created_at=stamp(10),
            )
        )
        db.flush()
        db.add(
            Meal(
                id="verified-meal",
                conversation_id="progress-room",
                creator_id=uid,
                client_key="verified-key",
                revision=1,
                status="completed",
                canteen_id=900,
                dish_id=9000,
                scheduled_at=stamp(10),
                timezone="Asia/Taipei",
                note="",
                created_at=stamp(10),
            )
        )
        db.flush()
        db.add_all(
            [
                Attendance(
                    meal_id="verified-meal", user_id=uid, rsvp="accepted", confirmed_at=stamp(10)
                ),
                Attendance(meal_id="verified-meal", user_id=peer, rsvp="accepted"),
            ]
        )
        db.flush()
        synchronize(db, uid, now=stamp(10, 14))
        assert facts(db, uid)["gold"] == 0
        db.get(Attendance, ("verified-meal", peer)).confirmed_at = stamp(10, 13)
        synchronize(db, uid, now=stamp(10, 14))
        assert facts(db, uid)["gold"] == 2
        assert db.scalar(select(Ledger.xp).where(Ledger.kind == "together")) == 40
        synchronize(db, uid, now=stamp(11))
        assert len(list(db.scalars(select(Ledger).where(Ledger.kind == "together")))) == 1


def test_public_stamp_payload_has_no_history_dates_or_private_fields(
    client, headers, account, session_factory, menu
):
    from app.modules.progression.service import synchronize

    uid = account["user"]["id"]
    peer = client.post(
        "/api/v1/auth/register", json={"username": "publicpeer", "password": "synthetic-password"}
    ).json()
    with session_factory() as db:
        meal(db, uid, 0, stamp(10))
        synchronize(db, uid, now=stamp(10))
        db.commit()
    response = client.get(
        f"/api/v1/progress/users/{uid}/public",
        headers={"Authorization": f"Bearer {peer['access_token']}"},
    )
    assert response.status_code == 200, response.text
    assert set(response.json()) == {"level", "frame", "collection", "stamps", "badges"}
    for forbidden in ("first_at", "created_at", "kcal", "spend", "meal_date", "dish_id", "partner"):
        assert forbidden not in response.text
    assert client.get("/api/v1/progress/me").status_code == 401


def test_photo_cannot_be_reassigned_to_new_same_second_log(session_factory, account, menu):
    from app.modules.club.models import MealLog
    from app.modules.progression.models import Ledger
    from app.modules.progression.service import synchronize

    uid = account["user"]["id"]
    with session_factory() as db:
        meal(db, uid, "z", stamp(10))
        db.get(MealLog, f"{uid}-z").meal_date = "2026-11-10"
        post(db, uid, 0, stamp(10), photo=True)
        synchronize(db, uid, now=stamp(10, 14))
        meal(db, uid, "a", stamp(10))
        db.get(MealLog, f"{uid}-a").meal_date = "2026-11-10"
        synchronize(db, uid, now=stamp(10, 14))
        assert sum(db.scalars(select(Ledger.xp).where(Ledger.kind == "photo"))) == 15


def test_season_colorway_is_bound_to_its_month_and_catches_up(session_factory, account):
    from app.modules.progression.service import collection, grant, synchronize

    uid = account["user"]["id"]
    december = int(datetime(2026, 12, 3, 12, tzinfo=TAIPEI).timestamp())
    with session_factory() as db:
        grant(db, uid, "test", "november", 1500, at=stamp(10))
        synchronize(db, uid, now=december)
        items = {i["key"]: i for i in collection(db, uid)["items"]}
        assert items["hoodie:seasonal_2026_11"]["unlocked"]
        assert not items["hoodie:seasonal_2026_12"]["unlocked"]


def test_together_photo_versions_are_allocated_once(session_factory, account, menu, client):
    from app.modules.club.models import MealLog
    from app.modules.progression.models import Ledger
    from app.modules.progression.service import synchronize
    from app.modules.together.models import MealPhoto, TogetherSession

    uid = account["user"]["id"]
    peer = client.post(
        "/api/v1/auth/register", json={"username": "versionpeer", "password": "synthetic-password"}
    ).json()["user"]["id"]
    with session_factory() as db:
        for i in range(2):
            meal(db, uid, i, stamp(10))
            db.get(MealLog, f"{uid}-{i}").meal_date = "2026-11-10"
        db.add(
            TogetherSession(
                id="photo-session",
                inviter_id=uid,
                invitee_id=peer,
                pair_key=":".join(sorted((uid, peer))),
                status="accepted",
                created_at=stamp(10),
                canteen_id=900,
            )
        )
        db.flush()
        db.add(
            MealPhoto(
                id="stable-photo-id",
                session_id="photo-session",
                owner_id=uid,
                media_key="first.jpg",
                created_at=stamp(10),
            )
        )
        db.flush()
        synchronize(db, uid, now=stamp(10, 14))
        synchronize(db, uid, now=stamp(10, 14))
        assert sum(db.scalars(select(Ledger.xp).where(Ledger.kind == "photo"))) == 15
        photo = db.get(MealPhoto, "stable-photo-id")
        photo.created_at, photo.media_key = stamp(10, 13), "replacement.jpg"
        synchronize(db, uid, now=stamp(10, 14))
        assert sum(db.scalars(select(Ledger.xp).where(Ledger.kind == "photo"))) == 30


@pytest.mark.parametrize("action", ["claim", "buy"])
def test_reward_rate_limits_are_per_user(client, headers, action):
    route = "quests/unknown/claim" if action == "claim" else "shop/unknown/buy"
    for _ in range(30):
        assert client.post(f"/api/v1/progress/{route}", headers=headers).status_code == 404
    assert client.post(f"/api/v1/progress/{route}", headers=headers).status_code == 429


def test_streak_partner_name_requires_both_visibility_flags(
    client, headers, account, session_factory
):
    from app.modules.progression import service

    peer = client.post(
        "/api/v1/auth/register", json={"username": "streakpeer", "password": "synthetic-password"}
    ).json()
    uid, partner = account["user"]["id"], peer["user"]["id"]
    pair = ":".join(sorted((uid, partner)))
    with session_factory() as db:
        service.grant(db, uid, "pair", f"{pair}/one", 0, data={"pair": pair, "recovery": False})
        service.save_visibility(db, uid, {"show_streaks": True})
        db.commit()
    path = f"/api/v1/progress/users/{uid}/public"
    assert client.get(path, headers=headers).json()["streaks"] == [{"count": 1}]
    with session_factory() as db:
        service.save_visibility(db, partner, {"show_streaks": True})
        db.commit()
    assert client.get(path, headers=headers).json()["streaks"] == [
        {"count": 1, "partner_name": peer["user"]["display_name"]}
    ]


@pytest.mark.parametrize(
    "surface",
    [
        "collection",
        "unseen_unlocks",
        "claim_unlocks",
        "leaderboard",
        "public_frame",
        "public_collection",
    ],
)
def test_progression_rarity_payloads_are_lowercase(
    client, headers, account, session_factory, surface
):
    """Every public rarity/frame boundary normalizes existing internal catalog values."""
    from app.modules.club.avatar_catalog import default_value
    from app.modules.club.wardrobe import CharacterProfile
    from app.modules.progression import quests, service
    from app.modules.progression.models import QuestClaim

    uid = account["user"]["id"]
    with session_factory() as db:
        now = service.now_seconds()
        service.grant(db, uid, "test", "before-level-three", 120)
        for key in (
            "stripe_knit:tomato",
            "hoodie:night_market_neon",
            "blazer:golden",
            "hoodie:seasonal_2026_11",
        ):
            service.award_unlock(db, uid, key, "Previously earned reward.", now)
        appearance = default_value()
        appearance["clothing"]["top"] = {"item": "hoodie", "color": "night_market_neon"}
        db.add(CharacterProfile(user_id=uid, appearance=appearance, revision=1, updated_at=now))
        quest_id = quests.quests(db, uid, now=now)["daily"][0]["id"]
        db.add(QuestClaim(user_id=uid, quest_id=quest_id, completed_at=now))
        db.commit()

    if surface == "claim_unlocks":
        response = client.post(f"/api/v1/progress/quests/{quest_id}/claim", headers=headers)
        assert response.status_code == 200, response.text
        assert [u["rarity"] for u in response.json()["unlocks"]] == ["rare"]
    elif surface == "collection":
        response = client.get("/api/v1/progress/collection", headers=headers)
        assert response.status_code == 200, response.text
        assert {i["rarity"] for i in response.json()["items"]} == {
            "common",
            "rare",
            "epic",
            "legendary",
            "seasonal",
        }
    elif surface == "unseen_unlocks":
        response = client.get("/api/v1/progress/me", headers=headers)
        assert response.status_code == 200, response.text
        assert {u["rarity"] for u in response.json()["unseen_unlocks"]} == {
            "rare",
            "epic",
            "legendary",
            "seasonal",
        }
    elif surface == "leaderboard":
        response = client.get("/api/v1/progress/leaderboard", headers=headers)
        assert response.status_code == 200, response.text
        assert [i["frame"] for i in response.json()["items"]] == ["epic"]
    else:
        response = client.get(f"/api/v1/progress/users/{uid}/public", headers=headers)
        assert response.status_code == 200, response.text
        if surface == "public_frame":
            assert response.json()["frame"] == "epic"
        else:
            assert {i["rarity"] for i in response.json()["collection"]["items"]} == {
                "common",
                "rare",
                "epic",
                "legendary",
                "seasonal",
            }


# --- Economy v2: daily check-in, daily shop, early level locks ---


def day_ts(day, hour=12):
    return int(datetime(2026, 12, day, hour, tzinfo=TAIPEI).timestamp())


def test_daily_claim_streak_gap_wrap_and_double(session_factory, account):
    from fastapi import HTTPException

    from app.modules.progression import rules, service

    uid = account["user"]["id"]
    with session_factory() as db:
        assert service.daily_status(db, uid, day_ts(1)) == {
            "claimed_today": False, "day": 1, "coins_today": 10,
        }
        first = service.claim_daily(db, uid, day_ts(1))
        assert first == {"day": 1, "coins": 10, "streak": 1, "next_claim_date": "2026-12-02"}
        with pytest.raises(HTTPException) as err:
            service.claim_daily(db, uid, day_ts(1, 23))
        assert err.value.status_code == 409
        assert service.daily_status(db, uid, day_ts(1))["claimed_today"] is True
        assert service.claim_daily(db, uid, day_ts(2))["day"] == 2
        assert service.claim_daily(db, uid, day_ts(3))["coins"] == 20
        for d in range(4, 9):
            last = service.claim_daily(db, uid, day_ts(d))
        assert last["streak"] == 8 and last["day"] == 1
        assert service.daily_status(db, uid, day_ts(9))["day"] == 2
        # gap: skip Dec 9 and 10, claim Dec 11 -> back to day 1
        assert service.claim_daily(db, uid, day_ts(11)) == {
            "day": 1, "coins": 10, "streak": 1, "next_claim_date": "2026-12-12",
        }
        db.rollback()
    assert rules.DAILY_REWARDS == (10, 15, 20, 25, 30, 40, 60)


def test_daily_day_eight_wraps_to_day_one(session_factory, account):
    from app.modules.progression import service

    uid = account["user"]["id"]
    with session_factory() as db:
        days = [service.claim_daily(db, uid, day_ts(d))["day"] for d in range(1, 10)]
        assert days == [1, 2, 3, 4, 5, 6, 7, 1, 2]
        db.rollback()


def test_shop_deterministic_four_items_and_buy_rules(session_factory, account):
    from fastapi import HTTPException

    from app.modules.progression import rules, service

    uid = account["user"]["id"]
    pool = [k for k, v in rules.UNLOCKS.items() if v[1] == "shop"]
    assert len(pool) >= 9
    with session_factory() as db:
        a = service.shop(db, uid, day_ts(5, 1))
        assert a == service.shop(db, uid, day_ts(5, 23))
        assert len(a["items"]) == 4 and a["date"] == "2026-12-05"
        assert a["refreshes_at"] == day_ts(6, 0)
        assert any(
            service.shop_keys(day_ts(d))[1] != service.shop_keys(day_ts(5))[1] for d in range(6, 12)
        )
        off = next(k for k in pool if k not in service.shop_keys(day_ts(5))[1])
        service.grant(db, uid, "test", "coins", 0, coins=2000)
        with pytest.raises(HTTPException) as err:
            service.buy(db, uid, off, day_ts(5))
        assert (err.value.status_code, err.value.detail) == (409, "Not in today's shop")
        # Epic is buyable when it is in the rotation
        epic = next(
            d for d in range(1, 29)
            if any(rules.UNLOCKS[k][0] == "Epic" for k in service.shop_keys(day_ts(d))[1])
        )
        key = next(k for k in service.shop_keys(day_ts(epic))[1] if rules.UNLOCKS[k][0] == "Epic")
        assert service.buy(db, uid, key, day_ts(epic))["coins_left"] == 2000 - 240
        owned = [i for i in service.shop(db, uid, day_ts(epic))["items"] if i["key"] == key]
        assert owned[0]["owned"] is True
        db.rollback()


def test_new_level_locks_and_curve(session_factory, account):
    from app.modules.progression import rules, service
    from app.modules.progression.models import Unlock

    uid = account["user"]["id"]
    assert [rules.UNLOCKS[k][4] for k in ("varsity:cyan", "varsity:tomato", "stripe_knit:forest")] == [3, 6, 9]
    assert (rules.xp_to_level(2), rules.xp_to_level(5), rules.xp_to_level(10)) == (50, 500, 2250)
    with session_factory() as db:
        service.grant(db, uid, "test", "xp", 150)  # level 3
        service.synchronize(db, uid)
        keys = {u.key for u in db.scalars(select(Unlock))}
        assert "varsity:cyan" in keys and "varsity:tomato" not in keys
        db.rollback()
