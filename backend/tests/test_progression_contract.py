"""Contract tests for BITE Progression API routes.

Specification: docs/features/SHARED-PROGRESSION.md (Section 6 - frozen API contract v1).
Black-box verification of /api/v1/progress/* routes via FastAPI TestClient:
- Shapes and required fields
- Status codes (200, 204, 401, 404, 409, 422, 429)
- Authentication and authorization checks
- Rate limiting (30 requests/minute per user on claim and buy)
"""

from uuid import uuid4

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
def sample_catalog(session_factory):
    """Seed sample campus canteens and dishes for progression and stamps."""
    with session_factory() as db:
        canteen_1 = Canteen(
            id=101,
            name="Shuimu Canteen",
            area="North",
            source="progression fixture",
            is_demo=True,
        )
        canteen_2 = Canteen(
            id=102,
            name="Xiao Chi Bu",
            area="South",
            source="progression fixture",
            is_demo=True,
        )
        db.add_all([canteen_1, canteen_2])
        db.flush()

        dish_1 = Dish(
            id=201,
            canteen_id=101,
            name="Grilled Pork Bento",
            price_twd=95,
            diet="omnivore",
            tags=["bento"],
            available=True,
            source="progression fixture",
            is_demo=True,
        )
        dish_2 = Dish(
            id=202,
            canteen_id=101,
            name="Vegetarian Fried Rice",
            price_twd=75,
            diet="vegetarian",
            tags=["rice"],
            available=True,
            source="progression fixture",
            is_demo=True,
        )
        dish_3 = Dish(
            id=203,
            canteen_id=102,
            name="Beef Noodle Soup",
            price_twd=120,
            diet="omnivore",
            tags=["noodles"],
            available=True,
            source="progression fixture",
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
            "display_name": f"User {username}",
            "password": "synthetic-test-password-1234",
        },
    )
    assert res.status_code == 201, f"Failed to register user {username}: {res.text}"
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
# Authentication (401 for all routes when unauthenticated)
# ==============================================================================


@pytest.mark.parametrize(
    "method,endpoint,body",
    [
        ("get", f"{API}/me", None),
        ("post", f"{API}/me/seen", {"keys": ["rare_item_1"]}),
        ("get", f"{API}/quests", None),
        ("post", f"{API}/quests/q_daily_01/claim", None),
        ("get", f"{API}/stamps", None),
        ("get", f"{API}/collection", None),
        ("post", f"{API}/shop/item_key_1/buy", None),
        ("get", f"{API}/achievements", None),
        ("get", f"{API}/leaderboard?scope=campus&period=season", None),
        ("get", f"{API}/visibility", None),
        ("put", f"{API}/visibility", {"show_level": True}),
        ("get", f"{API}/users/00000000-0000-0000-0000-000000000001/public", None),
    ],
)
def test_progression_routes_require_authentication(client, method, endpoint, body):
    """Contract: Every progression endpoint rejects requests without auth (401)."""
    func = getattr(client, method)
    res = func(endpoint, json=body) if body is not None else func(endpoint)
    assert res.status_code == 401
    assert "error" in res.json()


def test_progression_routes_reject_invalid_token(client):
    """Contract: Every progression endpoint rejects malformed or invalid bearer tokens (401)."""
    bad_headers = {"Authorization": "Bearer invalid.token.payload"}
    res = client.get(f"{API}/me", headers=bad_headers)
    assert res.status_code == 401


# ==============================================================================
# GET /api/v1/progress/me
# ==============================================================================


def test_get_progress_me_initial_shape_and_values(client):
    """Contract: GET /me returns progression overview matching section 6 shape."""
    user = make_user(client, "test_prog_me_init")
    res = client.get(f"{API}/me", headers=user["headers"])
    assert res.status_code == 200
    data = res.json()

    # Core level and XP attributes
    assert "level" in data and isinstance(data["level"], int)
    assert "xp" in data and isinstance(data["xp"], int)
    assert "xp_into_level" in data and isinstance(data["xp_into_level"], int)
    assert "xp_for_next_level" in data and isinstance(data["xp_for_next_level"], int)
    assert "coins" in data and isinstance(data["coins"], int)

    # Initial state for new account
    assert data["level"] == 1
    assert data["xp"] == 0
    assert data["xp_into_level"] == 0
    assert data["xp_for_next_level"] == 50  # Level 2 requires 50 XP

    # Season payload: {id: "2026-11", xp, tier}
    assert "season" in data
    assert isinstance(data["season"]["id"], str)
    assert isinstance(data["season"]["xp"], int)
    assert "tier" in data["season"]

    # Stamps summary: {dishes, venues, gold}
    assert "stamps" in data
    assert data["stamps"]["dishes"] == 0
    assert data["stamps"]["venues"] == 0
    assert data["stamps"]["gold"] == 0

    # Collection summary: {unlocked, total}
    assert "collection" in data
    assert isinstance(data["collection"]["unlocked"], int)
    assert isinstance(data["collection"]["total"], int)
    assert data["collection"]["unlocked"] <= data["collection"]["total"]

    # Unseen unlocks: [Unlock]
    assert "unseen_unlocks" in data
    assert isinstance(data["unseen_unlocks"], list)


# ==============================================================================
# POST /api/v1/progress/me/seen
# ==============================================================================


def test_post_progress_me_seen_success_and_validation(client):
    """Contract: POST /me/seen marks unlock keys as seen (204) and validates body (422)."""
    user = make_user(client, "test_prog_seen")

    # 422 on invalid payload (missing keys or wrong types)
    res_bad1 = client.post(f"{API}/me/seen", headers=user["headers"], json={})
    assert res_bad1.status_code == 422

    res_bad2 = client.post(
        f"{API}/me/seen", headers=user["headers"], json={"keys": "not-a-list"}
    )
    assert res_bad2.status_code == 422

    # Valid payload returns 204 No Content
    res_ok = client.post(
        f"{API}/me/seen",
        headers=user["headers"],
        json={"keys": ["item_starter_top", "item_starter_bottom"]},
    )
    assert res_ok.status_code == 204
    assert res_ok.content == b""


# ==============================================================================
# GET /api/v1/progress/quests
# ==============================================================================


def test_get_quests_returns_deterministic_daily_and_weekly(client):
    """Contract: GET /quests returns 3 daily and 3 weekly quests, stable across reloads."""
    user = make_user(client, "test_prog_quests")
    res1 = client.get(f"{API}/quests", headers=user["headers"])
    assert res1.status_code == 200
    data1 = res1.json()

    assert "daily" in data1 and isinstance(data1["daily"], list)
    assert "weekly" in data1 and isinstance(data1["weekly"], list)
    assert "resets" in data1
    assert "daily" in data1["resets"]
    assert "weekly" in data1["resets"]

    # Spec: exactly 3 daily and 3 weekly quests
    assert len(data1["daily"]) == 3
    assert len(data1["weekly"]) == 3

    # Validate Quest shape
    for quest in data1["daily"]:
        assert quest["period"] == "daily"
        assert isinstance(quest["id"], str)
        assert isinstance(quest["title"], str)
        assert isinstance(quest["description"], str)
        assert isinstance(quest["progress"], int)
        assert isinstance(quest["target"], int)
        assert quest["status"] in ("active", "completed", "claimed")
        assert "reward" in quest
        assert quest["reward"]["xp"] == 30  # Daily quest reward
        assert quest["reward"]["coins"] == 10

    for quest in data1["weekly"]:
        assert quest["period"] == "weekly"
        assert isinstance(quest["id"], str)
        assert quest["reward"]["xp"] == 120  # Weekly quest reward
        assert quest["reward"]["coins"] == 50

    # Determinism: reload gives exact same quests
    res2 = client.get(f"{API}/quests", headers=user["headers"])
    assert res2.status_code == 200
    data2 = res2.json()
    assert [q["id"] for q in data1["daily"]] == [q["id"] for q in data2["daily"]]
    assert [q["id"] for q in data1["weekly"]] == [q["id"] for q in data2["weekly"]]


# ==============================================================================
# POST /api/v1/progress/quests/{id}/claim
# ==============================================================================


def test_claim_quest_error_statuses_and_idempotency(client):
    """Contract: POST /quests/{id}/claim returns 404 for unknown quest, 409 for incomplete."""
    user = make_user(client, "test_prog_claim")

    # 404 for unknown quest ID or quest not assigned to user
    res_404 = client.post(
        f"{API}/quests/unknown_quest_id_999/claim",
        headers=user["headers"],
    )
    assert res_404.status_code == 404

    # 409 when attempting to claim an uncompleted (active) quest
    quests_res = client.get(f"{API}/quests", headers=user["headers"])
    assert quests_res.status_code == 200
    active_quest = quests_res.json()["daily"][0]
    assert active_quest["status"] == "active"

    res_409 = client.post(
        f"{API}/quests/{active_quest['id']}/claim",
        headers=user["headers"],
    )
    assert res_409.status_code == 409
    assert "error" in res_409.json()


# ==============================================================================
# GET /api/v1/progress/stamps
# ==============================================================================


def test_get_stamps_shape_and_milestones(client, sample_catalog):
    """Contract: GET /stamps returns venues, dishes, and milestones shapes."""
    user = make_user(client, "test_prog_stamps")
    res = client.get(f"{API}/stamps", headers=user["headers"])
    assert res.status_code == 200
    data = res.json()

    assert "venues" in data and isinstance(data["venues"], list)
    assert "dishes" in data and isinstance(data["dishes"], list)
    assert "milestones" in data and isinstance(data["milestones"], list)

    for milestone in data["milestones"]:
        assert "id" in milestone
        assert "label" in milestone
        assert isinstance(milestone["progress"], int)
        assert isinstance(milestone["target"], int)
        assert isinstance(milestone["reached"], bool)
        assert "reward" in milestone
        assert "xp" in milestone["reward"]
        assert "unlock_key" in milestone["reward"]


# ==============================================================================
# GET /api/v1/progress/collection
# ==============================================================================


def test_get_collection_shape_and_default_unlocks(client):
    """Contract: GET /collection returns all avatar items with rules and prices."""
    user = make_user(client, "test_prog_collection")
    res = client.get(f"{API}/collection", headers=user["headers"])
    assert res.status_code == 200
    data = res.json()

    assert "items" in data and isinstance(data["items"], list)
    assert len(data["items"]) > 0

    for item in data["items"]:
        assert "key" in item
        assert "item" in item
        assert "color" in item
        assert "slot" in item
        assert "label" in item
        assert item["rarity"] in ("common", "rare", "epic", "legendary", "seasonal")
        assert isinstance(item["unlocked"], bool)
        assert isinstance(item["equipped"], bool)
        assert "rule" in item
        assert item["rule"]["kind"] in (
            "default",
            "shop",
            "level",
            "milestone",
            "achievement",
            "streak",
            "season",
        )
        assert "text" in item["rule"]

        # price_coins is null unless rule.kind == "shop"
        if item["rule"]["kind"] == "shop":
            assert isinstance(item["price_coins"], int)
            assert item["price_coins"] > 0
        else:
            assert item["price_coins"] is None

        # Common starter items are unlocked for all users from the beginning
        if item["rarity"] == "common" and item["rule"]["kind"] != "shop":
            assert item["unlocked"] is True


# ==============================================================================
# POST /api/v1/progress/shop/{key}/buy
# ==============================================================================


def test_shop_buy_error_codes(client):
    """Contract: POST /shop/{key}/buy returns 404 unknown, 422 not for sale, 409 unowned/poor."""
    user = make_user(client, "test_prog_shop")

    # 404: Unknown key
    res_404 = client.post(
        f"{API}/shop/nonexistent_item_key_9999/buy",
        headers=user["headers"],
    )
    assert res_404.status_code == 404

    # 422: Epic, Legendary, Seasonal or Common items cannot be purchased in the shop
    col_res = client.get(f"{API}/collection", headers=user["headers"])
    assert col_res.status_code == 200
    items = col_res.json()["items"]

    # Common items are not for sale (422)
    common_item = next((i for i in items if i["rarity"] == "common"), None)
    if common_item:
        res_common = client.post(f"{API}/shop/{common_item['key']}/buy", headers=user["headers"])
        assert res_common.status_code == 422

    # Epic / Legendary items are not for sale (422)
    epic_or_legendary = next(
        (i for i in items if i["rarity"] in ("epic", "legendary", "seasonal")), None
    )
    if epic_or_legendary:
        res_epic = client.post(
            f"{API}/shop/{epic_or_legendary['key']}/buy", headers=user["headers"]
        )
        assert res_epic.status_code == 422

    # 409: Shop item when user has insufficient coins
    shop_item = next((i for i in items if i["rule"]["kind"] == "shop" and not i["unlocked"]), None)
    if shop_item:
        res_poor = client.post(f"{API}/shop/{shop_item['key']}/buy", headers=user["headers"])
        assert res_poor.status_code == 409


# ==============================================================================
# GET /api/v1/progress/achievements
# ==============================================================================


def test_get_achievements_shape(client):
    """Contract: GET /achievements returns bronze/silver/gold tiered achievements."""
    user = make_user(client, "test_prog_achieve")
    res = client.get(f"{API}/achievements", headers=user["headers"])
    assert res.status_code == 200
    data = res.json()

    assert isinstance(data, list)
    assert len(data) > 0
    for ach in data:
        assert "id" in ach
        assert "label" in ach
        assert ach["tier"] in (None, "bronze", "silver", "gold")
        assert isinstance(ach["progress"], int)
        assert "next_target" in ach


# ==============================================================================
# GET /api/v1/progress/leaderboard
# ==============================================================================


def test_get_leaderboard_validation_and_shape(client):
    """Contract: GET /leaderboard validates scope and period query params and returns rankings."""
    user = make_user(client, "test_prog_leaderboard")

    # 422 on invalid scope or period
    assert (
        client.get(
            f"{API}/leaderboard?scope=invalid&period=all",
            headers=user["headers"],
        ).status_code
        == 422
    )
    assert (
        client.get(
            f"{API}/leaderboard?scope=campus&period=invalid",
            headers=user["headers"],
        ).status_code
        == 422
    )

    # Valid queries across all combinations
    for scope in ("friends", "faculty", "campus"):
        for period in ("season", "all"):
            res = client.get(
                f"{API}/leaderboard?scope={scope}&period={period}",
                headers=user["headers"],
            )
            assert res.status_code == 200
            data = res.json()
            assert "items" in data and isinstance(data["items"], list)
            assert "self_rank" in data


# ==============================================================================
# GET & PUT /api/v1/progress/visibility
# ==============================================================================


def test_visibility_defaults_read_and_update(client):
    """Contract: GET/PUT /visibility manage section 5 toggles with strict defaults."""
    user = make_user(client, "test_prog_vis")

    # Check defaults as specified in Section 5
    res_get = client.get(f"{API}/visibility", headers=user["headers"])
    assert res_get.status_code == 200
    defaults = res_get.json()

    assert defaults["show_level"] is True
    assert defaults["show_collection"] is True
    assert defaults["show_stamps"] is True
    assert defaults["show_badges"] is True
    assert defaults["show_streaks"] is False
    assert defaults["leaderboard_opt_in"] is False

    # 422 on invalid payload
    res_inv = client.put(
        f"{API}/visibility",
        headers=user["headers"],
        json={"show_level": "not-a-bool"},
    )
    assert res_inv.status_code == 422

    # Update toggles
    new_settings = {
        "show_level": False,
        "show_collection": False,
        "show_stamps": False,
        "show_badges": False,
        "show_streaks": True,
        "leaderboard_opt_in": True,
    }
    res_put = client.put(f"{API}/visibility", headers=user["headers"], json=new_settings)
    assert res_put.status_code in (200, 204)

    # Verify update persisted
    res_updated = client.get(f"{API}/visibility", headers=user["headers"])
    assert res_updated.status_code == 200
    for k, v in new_settings.items():
        assert res_updated.json()[k] == v


# ==============================================================================
# GET /api/v1/progress/users/{id}/public
# ==============================================================================


def test_get_user_public_progress_unknown_user_404(client):
    """Contract: GET /users/{id}/public returns 404 for unknown user UUID."""
    user = make_user(client, "test_prog_pub_unknown")
    missing_id = str(uuid4())
    res = client.get(f"{API}/users/{missing_id}/public", headers=user["headers"])
    assert res.status_code == 404


# ==============================================================================
# Rate Limiting (30 requests/minute on claim and buy)
# ==============================================================================


def test_claim_and_buy_rate_limits_enforced_at_30_per_minute(client):
    """Contract: More than 30 claim or buy requests per minute per user returns 429."""
    user = make_user(client, "test_prog_ratelimit")

    # Issue 30 requests to the buy endpoint
    for _ in range(30):
        res = client.post(
            f"{API}/shop/nonexistent_key/buy",
            headers=user["headers"],
        )
        # Should be domain response (404), not rate limited (429)
        assert res.status_code == 404

    # 31st request within the same minute must be rate limited (429)
    res_throttled = client.post(
        f"{API}/shop/nonexistent_key/buy",
        headers=user["headers"],
    )
    assert res_throttled.status_code == 429
    assert "error" in res_throttled.json()

    # A different user has their own rate limit bucket and is not throttled
    user2 = make_user(client, "test_prog_ratelimit_other")
    res_other = client.post(
        f"{API}/shop/nonexistent_key/buy",
        headers=user2["headers"],
    )
    assert res_other.status_code == 404
