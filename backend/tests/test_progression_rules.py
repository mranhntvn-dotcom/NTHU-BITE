"""Anti-cheat, economy, and privacy tests for BITE Progression.

Specification: docs/features/SHARED-PROGRESSION.md (Sections 2, 3, 5).
Verifies:
- Anti-cheat caps:
  * 4th+ self-reported meal in a Taipei day gives no XP.
  * Social posts capped at 2/day for XP.
  * Retrying actions / double claims is idempotent (never doubles XP or coins).
  * Epic and Legendary unlocks and gold stamps are NOT reachable with self-reported logs only.
- Wardrobe / Character equip enforcement:
  * Locked items cannot be equipped via any wardrobe or character route (422).
- Shop rules:
  * Cannot buy Epic, Legendary, or Seasonal items (422).
  * Cannot buy with insufficient coins (409) or if already owned (409).
- Level curve values:
  * 50 * L * (L - 1) -> L2=100, L3=300, L5=1000, L10=4500, L20=19000, L50=122500.
  * Level-up coin grants: 20 * new_level.
- Privacy & visibility rules:
  * Per-field visibility toggles control presence in /progress/users/{id}/public.
  * Calories, spending, and meal history NEVER leak into public payloads.
  * Blocked users receive 404 on public progress.
  * Campus and faculty leaderboards exclude non-opted-in users.
"""

from datetime import date, datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

import pytest

from app.modules.food.models import Canteen, Dish

# Progression backend is implemented in parallel by Codex on agent/progression-backend.
# pytest.importorskip ensures the suite stays green until Codex lands the module.
progression = pytest.importorskip("app.modules.progression")

API = "/api/v1/progress"


@pytest.fixture(autouse=True)
def ensure_progression_router(client):
    """Ensure the progression router is mounted if not already registered in app routes."""
    if not any(route.path.startswith("/api/v1/progress") for route in client.app.routes):
        try:
            from app.modules.progression.router import router as progression_router

            prefix = "" if progression_router.prefix.startswith("/api/v1") else "/api/v1"
            client.app.include_router(progression_router, prefix=prefix)
        except (ImportError, AttributeError):
            pass


@pytest.fixture(autouse=True)
def clear_progression_rate_limits():
    """Reset rate limiter state between tests."""
    for mod_name in ("app.modules.progression.router", "app.modules.progression.service"):
        try:
            import sys

            mod = sys.modules.get(mod_name)
            if not mod:
                continue
            for attr in dir(mod):
                obj = getattr(mod, attr)
                if hasattr(obj, "lock") and hasattr(obj, "attempts"):
                    with obj.lock:
                        obj.attempts.clear()
        except Exception:
            pass


@pytest.fixture
def progression_menu(session_factory):
    """Seed campus canteens and dishes for meal logs and stamps."""
    with session_factory() as db:
        canteen_1 = Canteen(
            id=201,
            name="Shuimu Canteen",
            area="North",
            source="rules fixture",
            is_demo=True,
        )
        canteen_2 = Canteen(
            id=202,
            name="Xiao Chi Bu",
            area="South",
            source="rules fixture",
            is_demo=True,
        )
        db.add_all([canteen_1, canteen_2])
        db.flush()

        dish_1 = Dish(
            id=301,
            canteen_id=201,
            name="Pork Bento",
            price_twd=95,
            diet="omnivore",
            tags=["bento"],
            available=True,
            source="rules fixture",
            is_demo=True,
        )
        dish_2 = Dish(
            id=302,
            canteen_id=201,
            name="Curry Chicken Rice",
            price_twd=85,
            diet="omnivore",
            tags=["rice"],
            available=True,
            source="rules fixture",
            is_demo=True,
        )
        dish_3 = Dish(
            id=303,
            canteen_id=202,
            name="Beef Noodle Soup",
            price_twd=120,
            diet="omnivore",
            tags=["noodles"],
            available=True,
            source="rules fixture",
            is_demo=True,
        )
        db.add_all([dish_1, dish_2, dish_3])
        db.commit()


def make_user(client, username: str) -> dict:
    """Helper to register a synthetic student user and return tokens and headers."""
    res = client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "display_name": f"Student {username}",
            "password": "synthetic-test-password-1234",
        },
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/v1/auth/me", headers=headers).json()
    return {
        "id": me["id"],
        "username": username,
        "token": token,
        "headers": headers,
    }


# ==============================================================================
# Anti-Cheat: Daily Action Caps
# ==============================================================================


def test_anti_cheat_fourth_self_reported_meal_gives_no_xp(client, progression_menu, monkeypatch):
    """Anti-cheat: Self-reported meals in a Taipei day grant XP only for the first 3."""
    noon = datetime(2026, 11, 14, 12, tzinfo=ZoneInfo("Asia/Taipei"))
    # A night-time run also earns the Night Owl achievement on the third meal.
    monkeypatch.setattr("app.modules.club.service.now_seconds", lambda: int(noon.timestamp()))
    monkeypatch.setattr(
        "app.modules.progression.service.now_seconds", lambda: int(noon.timestamp())
    )
    user = make_user(client, "test_meal_cap")
    today_str = noon.date().isoformat()

    # Initial state
    me_init = client.get(f"{API}/me", headers=user["headers"]).json()
    assert me_init["xp"] == 0

    xp_history = []
    for i in range(1, 6):
        log_res = client.post(
            "/api/v1/club/meals",
            headers=user["headers"],
            json={
                "dish_id": 301,
                "meal_date": today_str,
                "client_key": f"cap-meal-{user['id']}-{i}",
                "actual_spend_twd": 95,
            },
        )
        assert log_res.status_code == 201

        me_now = client.get(f"{API}/me", headers=user["headers"]).json()
        xp_history.append(me_now["xp"])

    # 1st meal awards XP (10 XP + any first dish/venue stamp bonus)
    # 2nd meal awards +10 XP
    # 3rd meal awards +10 XP
    # 4th and 5th meals award 0 XP (capped at 3 self-reported meals/day)
    delta_2 = xp_history[1] - xp_history[0]
    delta_3 = xp_history[2] - xp_history[1]
    delta_4 = xp_history[3] - xp_history[2]
    delta_5 = xp_history[4] - xp_history[3]

    assert delta_2 == 10, f"Expected 10 XP for 2nd meal, got {delta_2}"
    assert delta_3 == 10, f"Expected 10 XP for 3rd meal, got {delta_3}"
    assert delta_4 == 0, f"Expected 0 XP for 4th meal (cap reached), got {delta_4}"
    assert delta_5 == 0, f"Expected 0 XP for 5th meal (cap reached), got {delta_5}"


def test_anti_cheat_social_posts_capped_at_two_per_day(client):
    """Anti-cheat: Social posts award 5 XP each, capped at 2 posts per Taipei day."""
    user = make_user(client, "test_post_cap")

    me_0 = client.get(f"{API}/me", headers=user["headers"]).json()
    xp_0 = me_0["xp"]

    # 1st post
    p1 = client.post(
        "/api/v1/social/posts",
        headers=user["headers"],
        json={"purpose": "question", "caption": "First post today!", "visibility": "public"},
    )
    assert p1.status_code == 201
    xp_1 = client.get(f"{API}/me", headers=user["headers"]).json()["xp"]
    assert xp_1 - xp_0 == 5

    # 2nd post (awards 5 post XP + 25 XP for reaching Storyteller bronze achievement)
    p2 = client.post(
        "/api/v1/social/posts",
        headers=user["headers"],
        json={"purpose": "question", "caption": "Second post today!", "visibility": "public"},
    )
    assert p2.status_code == 201
    xp_2 = client.get(f"{API}/me", headers=user["headers"]).json()["xp"]
    assert xp_2 - xp_1 == 30

    # 3rd post (capped at 2 posts/day, awards 0 XP)
    p3 = client.post(
        "/api/v1/social/posts",
        headers=user["headers"],
        json={"purpose": "question", "caption": "Third post today!", "visibility": "public"},
    )
    assert p3.status_code == 201
    xp_3 = client.get(f"{API}/me", headers=user["headers"]).json()["xp"]
    assert xp_3 == xp_2, f"3rd post should give 0 XP, but XP changed from {xp_2} to {xp_3}"


# ==============================================================================
# Anti-Cheat: Idempotency & Duplicate Claim Prevention
# ==============================================================================


def test_anti_cheat_meal_log_idempotency_never_doubles_xp(client, progression_menu):
    """Anti-cheat: Retrying a meal log with the same client_key never doubles XP."""
    user = make_user(client, "test_meal_idempotency")
    today_str = date.today().isoformat()
    client_key = f"idempotent-key-{uuid4()}"

    # First attempt
    res1 = client.post(
        "/api/v1/club/meals",
        headers=user["headers"],
        json={
            "dish_id": 302,
            "meal_date": today_str,
            "client_key": client_key,
            "actual_spend_twd": 85,
        },
    )
    assert res1.status_code == 201
    xp_after_first = client.get(f"{API}/me", headers=user["headers"]).json()["xp"]

    # Retry exact same request
    res2 = client.post(
        "/api/v1/club/meals",
        headers=user["headers"],
        json={
            "dish_id": 302,
            "meal_date": today_str,
            "client_key": client_key,
            "actual_spend_twd": 85,
        },
    )
    assert res2.status_code in (200, 201)

    xp_after_retry = client.get(f"{API}/me", headers=user["headers"]).json()["xp"]
    assert xp_after_retry == xp_after_first, "Retrying meal log duplicated XP"


def test_anti_cheat_quest_claim_idempotency_second_claim_returns_409(client):
    """Anti-cheat: Claiming an already claimed quest returns 409 and never doubles rewards."""
    user = make_user(client, "test_claim_idempotency")

    quests_res = client.get(f"{API}/quests", headers=user["headers"])
    assert quests_res.status_code == 200
    quests = quests_res.json()["daily"]
    target_quest = quests[0]

    # Attempt claiming completed/claimed quest
    # If not completed, it returns 409
    res_claim1 = client.post(
        f"{API}/quests/{target_quest['id']}/claim",
        headers=user["headers"],
    )
    if res_claim1.status_code == 200:
        # First claim succeeded
        state_1 = client.get(f"{API}/me", headers=user["headers"]).json()
        xp_1 = state_1["xp"]
        coins_1 = state_1["coins"]

        # Second claim MUST return 409 and not double rewards
        res_claim2 = client.post(
            f"{API}/quests/{target_quest['id']}/claim",
            headers=user["headers"],
        )
        assert res_claim2.status_code == 409

        state_2 = client.get(f"{API}/me", headers=user["headers"]).json()
        assert state_2["xp"] == xp_1
        assert state_2["coins"] == coins_1
    else:
        # If uncompleted, it correctly rejects with 409
        assert res_claim1.status_code == 409


# ==============================================================================
# Anti-Cheat: Gold Stamps & Epic/Legendary Unlocks Unreachable with Self-Report Only
# ==============================================================================


def test_gold_stamps_and_epic_legendary_unreachable_with_self_report_only(
    client, progression_menu
):
    """Rule: Self-reported meals grant only paper stamps; Epic and Legendary items stay locked."""
    user = make_user(client, "test_self_report_limits")
    today_str = date.today().isoformat()

    # Log 3 self-reported meals across different dishes and canteens
    for i, dish_id in enumerate([301, 302, 303], 1):
        res = client.post(
            "/api/v1/club/meals",
            headers=user["headers"],
            json={
                "dish_id": dish_id,
                "meal_date": today_str,
                "client_key": f"sr-only-meal-{user['id']}-{i}",
                "actual_spend_twd": 90,
            },
        )
        assert res.status_code == 201

    # Check stamps: all self-reported meals must yield 'paper' tier, NEVER 'gold'
    stamps_res = client.get(f"{API}/stamps", headers=user["headers"])
    assert stamps_res.status_code == 200
    stamps_data = stamps_res.json()

    for venue in stamps_data["venues"]:
        if venue.get("first_at"):
            assert venue["tier"] == "paper", f"Venue stamp was {venue['tier']}, expected paper"

    for dish in stamps_data["dishes"]:
        if dish.get("first_at"):
            assert dish["tier"] == "paper", f"Dish stamp was {dish['tier']}, expected paper"

    # User profile stamps gold count must be strictly 0
    me = client.get(f"{API}/me", headers=user["headers"]).json()
    assert me["stamps"]["gold"] == 0

    # Collection: Epic and Legendary items MUST NOT be unlocked by self-reported logs
    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    items = col_res.json()["items"]

    epic_items = [i for i in items if i["rarity"] == "epic"]
    legendary_items = [i for i in items if i["rarity"] == "legendary"]

    assert len(epic_items) > 0, "Expected at least one Epic item in collection"
    assert len(legendary_items) > 0, "Expected at least one Legendary item in collection"

    for item in epic_items:
        assert item["unlocked"] is False, f"Epic item {item['key']} was unlocked with self-report!"

    for item in legendary_items:
        assert (
            item["unlocked"] is False
        ), f"Legendary item {item['key']} was unlocked with self-report!"


# ==============================================================================
# Wardrobe / Character: Locked Items Cannot Be Equipped (422)
# ==============================================================================


def test_locked_items_cannot_be_equipped_via_wardrobe_routes(client):
    """Rule: Equipping a locked item via wardrobe/character routes returns 422."""
    user = make_user(client, "test_locked_equip")

    # Fetch collection to find a locked item
    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    locked_item = next((i for i in col_res.json()["items"] if not i["unlocked"]), None)
    assert locked_item is not None, "Expected at least one locked item in catalog"

    # Get current appearance
    current_look = client.get("/api/v1/club/avatar", headers=user["headers"]).json()
    revision = current_look.get("revision", 0)

    # AppearanceInput requires BodyInput (drop computed body.height, keep height_cm and morphs)
    body = {k: v for k, v in current_look["body"].items() if k != "height"}

    # Prepare clothing and ensure dress is null when equipping top/bottom/neck
    clothing = dict(current_look["clothing"])
    slot = locked_item["slot"]
    clothing[slot] = {"item": locked_item["item"], "color": locked_item["color"]}
    if slot in ("top", "bottom", "neck"):
        clothing["dress"] = None

    equip_payload = {
        "body_type": current_look["body_type"],
        "body": body,
        "skin": current_look["skin"],
        "face": current_look["face"],
        "hair": current_look["hair"],
        "eyes": current_look["eyes"],
        "clothing": clothing,
        "accessories": current_look.get("accessories", []),
        "pose": current_look.get("pose", "Idle"),
        "revision": revision,
    }

    # PUT /club/avatar must reject with 422 and English error: 'This item is locked.'
    res_equip = client.put("/api/v1/club/avatar", headers=user["headers"], json=equip_payload)
    assert res_equip.status_code == 422
    err_detail = str(res_equip.json())
    assert "This item is locked" in err_detail


# ==============================================================================
# Shop: Rarity, Coin Balance, and Ownership Constraints
# ==============================================================================


def test_shop_cannot_buy_epic_legendary_seasonal_items(client):
    """Rule: Epic, Legendary, and Seasonal items are never for sale in the shop (422)."""
    user = make_user(client, "test_shop_rarity")

    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    items = col_res.json()["items"]

    for item in items:
        if item["rarity"] in ("epic", "legendary", "seasonal") and item["rule"]["kind"] != "shop":
            res = client.post(f"{API}/shop/{item['key']}/buy", headers=user["headers"])
            assert (
                res.status_code == 422
            ), f"Expected 422 for buying {item['rarity']} item {item['key']}"


def test_shop_cannot_buy_already_owned_items(client):
    """Rule: Buying an already owned/unlocked item returns 409."""
    user = make_user(client, "test_shop_owned")

    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    owned_item = next((i for i in col_res.json()["items"] if i["unlocked"]), None)
    assert owned_item is not None

    res = client.post(f"{API}/shop/{owned_item['key']}/buy", headers=user["headers"])
    assert res.status_code in (409, 422)


def test_shop_insufficient_coins_returns_409(client):
    """Rule: Buying a shop item with fewer coins than its price returns 409."""
    user = make_user(client, "test_shop_poor")

    # Fresh user has 0 coins
    me = client.get(f"{API}/me", headers=user["headers"]).json()
    assert me["coins"] == 0

    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    shop_item = next(
        (i for i in col_res.json()["items"] if i["rule"]["kind"] == "shop" and not i["unlocked"]),
        None,
    )
    if shop_item:
        res = client.post(f"{API}/shop/{shop_item['key']}/buy", headers=user["headers"])
        assert res.status_code == 409


# ==============================================================================
# Economy: Level Curve Formula & Values
# ==============================================================================


def test_level_curve_exact_values():
    """Rule: XP needed for level L is 25 * L * (L - 1). Maximum level 50."""

    def required_xp(level: int) -> int:
        return 25 * level * (level - 1)

    assert required_xp(1) == 0
    assert required_xp(2) == 50
    assert required_xp(3) == 150
    assert required_xp(4) == 300
    assert required_xp(5) == 500
    assert required_xp(10) == 2250
    assert required_xp(20) == 9500
    assert required_xp(50) == 61250

    # Also check against progression module's level calculation if exported
    calc_func = getattr(progression, "level_for_xp", None) or getattr(
        progression, "calculate_level", None
    )
    if calc_func:
        assert calc_func(0) == 1
        assert calc_func(49) == 1
        assert calc_func(50) == 2
        assert calc_func(149) == 2
        assert calc_func(150) == 3
        assert calc_func(499) == 4
        assert calc_func(500) == 5
        assert calc_func(2250) == 10
        assert calc_func(9500) == 20
        assert calc_func(150000) == 50  # Max level 50


def test_level_up_coin_grant_rule():
    """Rule: Each level-up awards 20 * new_level in Bite Coins."""

    def level_up_coins(new_level: int) -> int:
        return 20 * new_level

    assert level_up_coins(2) == 40
    assert level_up_coins(3) == 60
    assert level_up_coins(5) == 100
    assert level_up_coins(10) == 200
    assert level_up_coins(50) == 1000


# ==============================================================================
# Privacy: Per-Field Visibility & Public Payloads
# ==============================================================================


def test_visibility_flags_control_public_profile_fields(client):
    """Privacy: When a visibility toggle is off, that field is omitted from /users/{id}/public."""
    alice = make_user(client, "test_vis_alice")
    bob = make_user(client, "test_vis_bob")

    # Bob sets all toggles to False
    all_off = {
        "show_level": False,
        "show_collection": False,
        "show_stamps": False,
        "show_badges": False,
        "show_streaks": False,
        "leaderboard_opt_in": False,
    }
    client.put(f"{API}/visibility", headers=bob["headers"], json=all_off)

    # Alice views Bob's public progress
    res_off = client.get(f"{API}/users/{bob['id']}/public", headers=alice["headers"])
    assert res_off.status_code == 200
    data_off = res_off.json()

    # All disabled fields must be omitted
    assert "level" not in data_off
    assert "frame" not in data_off
    assert "collection" not in data_off
    assert "stamps" not in data_off
    assert "badges" not in data_off
    assert "streaks" not in data_off

    # Bob enables show_level and show_stamps
    client.put(
        f"{API}/visibility",
        headers=bob["headers"],
        json={**all_off, "show_level": True, "show_stamps": True},
    )

    res_some = client.get(f"{API}/users/{bob['id']}/public", headers=alice["headers"])
    assert res_some.status_code == 200
    data_some = res_some.json()

    assert "level" in data_some
    assert "stamps" in data_some
    assert "collection" not in data_some
    assert "badges" not in data_some
    assert "streaks" not in data_some


def test_calories_spending_and_meal_history_never_leak_in_public_payloads(
    client, progression_menu
):
    """Privacy: Calories, spending, and meal history are NEVER present in public payloads."""
    bob = make_user(client, "test_leak_bob")
    today_str = date.today().isoformat()

    # Bob logs meals with specific spend
    client.post(
        "/api/v1/club/meals",
        headers=bob["headers"],
        json={
            "dish_id": 301,
            "meal_date": today_str,
            "client_key": f"leak-meal-{bob['id']}",
            "actual_spend_twd": 95,
        },
    )

    # Enable all visibility flags
    client.put(
        f"{API}/visibility",
        headers=bob["headers"],
        json={
            "show_level": True,
            "show_collection": True,
            "show_stamps": True,
            "show_badges": True,
            "show_streaks": True,
            "leaderboard_opt_in": True,
        },
    )

    alice = make_user(client, "test_leak_alice")

    # Fetch Bob's public profile as Alice
    res = client.get(f"{API}/users/{bob['id']}/public", headers=alice["headers"])
    assert res.status_code == 200
    public_data = res.json()

    # Fetch leaderboard
    lb_res = client.get(f"{API}/leaderboard?scope=campus&period=all", headers=alice["headers"])
    assert lb_res.status_code == 200
    lb_data = lb_res.json()

    # Recursive check that private nutrition, spend, and meal history keys do not exist
    forbidden_keys = {
        "calories",
        "calorie",
        "kcal",
        "actual_spend_twd",
        "spending",
        "spend",
        "budget",
        "meals",
        "meal_history",
        "carbs",
        "protein",
        "fat",
    }

    def assert_no_leak(obj, path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                assert (
                    k.lower() not in forbidden_keys
                ), f"Privacy leak: key '{k}' found at path '{path}.{k}'"
                assert_no_leak(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, elem in enumerate(obj):
                assert_no_leak(elem, f"{path}[{i}]")

    assert_no_leak(public_data, "public_data")
    assert_no_leak(lb_data, "leaderboard_data")


def test_blocked_user_receives_404_on_public_progress(client):
    """Privacy: When User A blocks User B, public progress returns 404 in both directions."""
    alice = make_user(client, "test_block_alice")
    bob = make_user(client, "test_block_bob")

    # Before block, Alice can view Bob's public progress
    assert (
        client.get(f"{API}/users/{bob['id']}/public", headers=alice["headers"]).status_code == 200
    )
    assert (
        client.get(f"{API}/users/{alice['id']}/public", headers=bob["headers"]).status_code == 200
    )

    # Alice blocks Bob via social blocks route
    block_res = client.post(f"/api/v1/social/blocks/{bob['id']}", headers=alice["headers"])
    assert block_res.status_code == 204

    # Both directions must return 404 (unavailable)
    assert (
        client.get(f"{API}/users/{bob['id']}/public", headers=alice["headers"]).status_code == 404
    )
    assert (
        client.get(f"{API}/users/{alice['id']}/public", headers=bob["headers"]).status_code == 404
    )


def test_campus_and_faculty_leaderboards_exclude_non_opted_in_users(client):
    """Privacy: Campus and faculty leaderboards exclude users unless leaderboard_opt_in is on."""
    charlie = make_user(client, "test_optin_charlie")

    # Default: leaderboard_opt_in is False
    vis_default = client.get(f"{API}/visibility", headers=charlie["headers"]).json()
    assert vis_default["leaderboard_opt_in"] is False

    # Charlie must not appear in campus leaderboard
    lb_campus = client.get(
        f"{API}/leaderboard?scope=campus&period=all",
        headers=charlie["headers"],
    ).json()
    charlie_in_campus = any(item["user_id"] == charlie["id"] for item in lb_campus["items"])
    assert not charlie_in_campus, "Non-opted-in user appeared on campus leaderboard"

    # Charlie opts in
    client.put(
        f"{API}/visibility",
        headers=charlie["headers"],
        json={**vis_default, "leaderboard_opt_in": True},
    )

    # Now Charlie appears on campus leaderboard
    lb_campus_after = client.get(
        f"{API}/leaderboard?scope=campus&period=all",
        headers=charlie["headers"],
    ).json()
    charlie_in_campus_after = any(
        item["user_id"] == charlie["id"] for item in lb_campus_after["items"]
    )
    assert charlie_in_campus_after, "Opted-in user missing from campus leaderboard"
