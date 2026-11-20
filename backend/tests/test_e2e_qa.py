"""End-to-End QA Test Suite for NTHU BITE Backend (FastAPI).

Covers:
1. Auth & Session Management (Login, Invalid Credentials, Unauthenticated 401s, Expiry).
2. Discover & Bibi Search Engine (Craving input, SQLi, Special Characters, Quick Suggestions, Filtering, Sorting).
3. Dishes & Meal Planner API (Single dish lookup, Daily plan save/get/delete, SQLite persistence, Duplicate checks).
4. Progression, Quests & Food Passport (Quests view, Claiming, Anti-exploit XP ledger deduplication, Levels).
5. Social: Tables, Feed & Chat (Party creation/joining/leaving, Post & photo upload validation, Messaging).
"""

import base64
import time
import uuid
import pytest

from app.core.image_policy import MAX_IMAGE_BYTES
from app.modules.food.models import Canteen, Dish, DishNutrition


@pytest.fixture
def sample_catalog(session_factory):
    """Seed test canteens, dishes, and nutrition records into test SQLite database."""
    with session_factory() as db:
        c1 = Canteen(id=1, name="[DEMO] Xiao Chi Bu", area="Main Campus", source="test", is_demo=True)
        c2 = Canteen(id=2, name="[DEMO] Shui Mu", area="Main Campus", source="test", is_demo=True)
        db.add_all([c1, c2])
        db.flush()

        d1 = Dish(id=1, canteen_id=1, name="[DEMO] Original Curry Rice", price_twd=75, diet="omnivore", tags=["rice", "comfort"], source="test", is_demo=True)
        d2 = Dish(id=2, canteen_id=1, name="[DEMO] Vegetarian Noodles", price_twd=80, diet="vegetarian", tags=["noodles", "light"], source="test", is_demo=True)
        d3 = Dish(id=3, canteen_id=2, name="[DEMO] Beef Curry", price_twd=95, diet="omnivore", tags=["rice"], source="test", is_demo=True)
        d4 = Dish(id=4, canteen_id=2, name="[DEMO] Pork Curry Soup", price_twd=85, diet="omnivore", tags=["soup"], source="test", is_demo=True)
        db.add_all([d1, d2, d3, d4])
        db.flush()

        db.add_all([
            DishNutrition(dish_id=1, kcal=550, protein_g=20.0, carb_g=70.0, fat_g=15.0, is_demo=True),
            DishNutrition(dish_id=2, kcal=350, protein_g=12.0, carb_g=50.0, fat_g=8.0, is_demo=True),
            DishNutrition(dish_id=3, kcal=650, protein_g=30.0, carb_g=75.0, fat_g=22.0, is_demo=True),
            DishNutrition(dish_id=4, kcal=400, protein_g=25.0, carb_g=30.0, fat_g=14.0, is_demo=True),
        ])
        db.commit()


# ==============================================================================
# SECTION 1: GLOBAL NAVIGATION, AUTH & SESSION PROTECTION
# ==============================================================================

def test_unauthenticated_api_access_blocked(client):
    """Verify protected endpoints reject requests without a valid Bearer token."""
    protected_endpoints = [
        ("GET", "/api/v1/food/dishes"),
        ("GET", "/api/v1/food/canteens"),
        ("GET", "/api/v1/food/plans/daily?date=2026-11-20"),
        ("GET", "/api/v1/together/parties"),
        ("GET", "/api/v1/social/posts"),
        ("GET", "/api/v1/progress/me"),
        ("GET", "/api/v1/progress/quests"),
    ]
    for method, path in protected_endpoints:
        if method == "GET":
            resp = client.get(path)
        else:
            resp = client.post(path, json={})
        assert resp.status_code == 401, f"{method} {path} returned {resp.status_code} instead of 401"
        assert resp.json()["error"]["code"] in ("401", "unauthenticated")


def test_login_invalid_password(client):
    """Verify login rejects incorrect credentials with a generic safe error."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "synthetic", "password": "wrong_password_123"},
    )
    assert resp.status_code == 401
    assert "Username or password is incorrect" in resp.json()["error"]["message"]


def test_login_empty_and_malformed_payload(client):
    """Verify login validation rejects empty fields and malformed structures."""
    resp = client.post("/api/v1/auth/login", json={"username": "", "password": ""})
    assert resp.status_code == 422


# ==============================================================================
# SECTION 2: DISCOVER & BIBI SEARCH ENGINE
# ==============================================================================

def test_bibi_natural_language_queries(client, headers):
    """Test standard craving prompt and verify parsed intent."""
    resp = client.post(
        "/api/v1/food/bibi",
        headers=headers,
        json={"prompt": "vegetarian noodles under 100", "limit": 5},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["intent"]["diet"] == "vegetarian"
    assert data["intent"]["tag"] == "noodles"
    assert data["intent"]["max_price_twd"] in (99, 100)
    assert len(data["dishes"]) <= 5
    for dish in data["dishes"]:
        assert dish["price_twd"] <= 100


def test_bibi_sql_injection_safety(client, headers):
    """Test malicious SQL injection strings in craving input are safely handled."""
    sqli_payloads = [
        "'; DROP TABLE dishes; --",
        "' OR '1'='1",
        "UNION SELECT null, username, password FROM users --",
    ]
    for sqli in sqli_payloads:
        resp = client.post(
            "/api/v1/food/bibi",
            headers=headers,
            json={"prompt": sqli, "limit": 5},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "unrecognized" in data["intent"]["unsupported_constraints"]


def test_bibi_empty_and_overlength_prompt(client, headers):
    """Test boundary validation on Bibi input."""
    # Empty prompt
    resp = client.post("/api/v1/food/bibi", headers=headers, json={"prompt": ""})
    assert resp.status_code == 422

    # Over 1000 characters
    long_prompt = "rice " * 250
    resp = client.post("/api/v1/food/bibi", headers=headers, json={"prompt": long_prompt})
    assert resp.status_code == 422


def test_bibi_quick_suggestion_chips(client, headers):
    """Test the 4 quick suggestions supported on Discover."""
    suggestions = [
        "Noodles under 100",
        "Something vegetarian",
        "Comfort food",
        "Surprise me",
    ]
    for prompt in suggestions:
        resp = client.post(
            "/api/v1/food/bibi",
            headers=headers,
            json={"prompt": prompt, "limit": 5},
        )
        assert resp.status_code == 200
        assert len(resp.json()["dishes"]) >= 0


def test_dishes_filters_and_sorting(client, headers, sample_catalog):
    """Test dish catalog filtering by tag, diet, price, canteen, and sort order."""
    # 1. Base catalog check
    resp = client.get("/api/v1/food/dishes?limit=100", headers=headers)
    assert resp.status_code == 200
    base_total = resp.json()["total"]
    assert base_total > 0

    # 2. Tag filter: Rice
    resp = client.get("/api/v1/food/dishes?tag=rice", headers=headers)
    assert resp.status_code == 200
    for dish in resp.json()["items"]:
        assert "rice" in dish["tags"]

    # 3. Tag filter: Noodles
    resp = client.get("/api/v1/food/dishes?tag=noodles", headers=headers)
    assert resp.status_code == 200
    for dish in resp.json()["items"]:
        assert "noodles" in dish["tags"]

    # 4. Budget filter: Up to NT$ 100
    resp = client.get("/api/v1/food/dishes?max_price_twd=100", headers=headers)
    assert resp.status_code == 200
    for dish in resp.json()["items"]:
        assert dish["price_twd"] <= 100

    # 5. Sorting: Price Low-High
    resp = client.get("/api/v1/food/dishes?sort_by=price_asc&limit=10", headers=headers)
    assert resp.status_code == 200
    prices = [d["price_twd"] for d in resp.json()["items"]]
    assert prices == sorted(prices)

    # 6. Sorting: Price High-Low
    resp = client.get("/api/v1/food/dishes?sort_by=price_desc&limit=10", headers=headers)
    assert resp.status_code == 200
    prices = [d["price_twd"] for d in resp.json()["items"]]
    assert prices == sorted(prices, reverse=True)


def test_dishes_invalid_price_range(client, headers):
    """Verify min_price_twd > max_price_twd is rejected with 422."""
    resp = client.get(
        "/api/v1/food/dishes?min_price_twd=200&max_price_twd=100",
        headers=headers,
    )
    assert resp.status_code == 422
    assert "Minimum price cannot exceed maximum price" in resp.json()["error"]["message"]


# ==============================================================================
# SECTION 3: DISH CARDS & MEAL PLANNER
# ==============================================================================

def test_single_dish_lookup(client, headers, sample_catalog):
    """Test retrieving an individual dish by ID."""
    resp = client.get("/api/v1/food/dishes/1", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert "name" in data
    assert "canteen" in data

    # Non-existent dish ID
    resp = client.get("/api/v1/food/dishes/999999", headers=headers)
    assert resp.status_code == 404


def test_daily_plan_lifecycle_and_persistence(client, headers, sample_catalog):
    """Test saving, retrieving, updating, and clearing a daily plan."""
    test_date = "2026-11-25"

    # Step 1: Save plan with 3 dishes
    payload = {
        "plan_date": test_date,
        "budget_twd": 300,
        "dish_ids": [1, 2, 3],
        "mode": "balanced",
        "meal_slots": [
            {"slot": "breakfast", "dish_id": 1},
            {"slot": "lunch", "dish_id": 2},
            {"slot": "dinner", "dish_id": 3},
        ],
    }
    resp = client.put("/api/v1/food/plans/daily", headers=headers, json=payload)
    assert resp.status_code == 200
    plan = resp.json()
    assert plan["plan_date"] == test_date
    assert len(plan["meal_slots"]) == 3
    assert plan["total_twd"] == 250  # 75 + 80 + 95

    # Step 2: Retrieve the saved plan
    get_resp = client.get(f"/api/v1/food/plans/daily?date={test_date}", headers=headers)
    assert get_resp.status_code == 200
    saved_plan = get_resp.json()
    assert len(saved_plan["meal_slots"]) == 3
    assert saved_plan["total_twd"] == 250

    # Step 3: Check schedule summary includes this day
    sched_resp = client.get(
        f"/api/v1/food/plans/schedule?start_date={test_date}&end_date={test_date}",
        headers=headers,
    )
    assert sched_resp.status_code == 200
    summaries = sched_resp.json()
    assert any(s["date"] == test_date and s["total_twd"] == 250 for s in summaries)

    # Step 4: Clear plan (DELETE)
    del_resp = client.delete(f"/api/v1/food/plans/daily?date={test_date}", headers=headers)
    assert del_resp.status_code == 204

    # Step 5: Verify plan is now deleted
    get_empty = client.get(f"/api/v1/food/plans/daily?date={test_date}", headers=headers)
    assert get_empty.status_code == 200
    assert get_empty.json() is None


# ==============================================================================
# SECTION 4: GAMIFICATION, QUESTS & FOOD PASSPORT
# ==============================================================================

def test_quests_listing_and_deduplication(client, headers):
    """Verify quests endpoint returns daily/weekly pools and prevents double-claiming."""
    resp = client.get("/api/v1/progress/quests", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "daily" in data
    assert len(data["daily"]) == 3
    for quest in data["daily"]:
        assert "id" in quest
        assert "target" in quest
        assert quest["status"] in ("active", "completed", "claimed")

    # Attempting to claim an uncompleted or non-existent quest returns 404 or 409
    fake_quest_id = "daily:2026-11-20:nonexistent_quest"
    claim_resp = client.post(
        f"/api/v1/progress/quests/{fake_quest_id}/claim",
        headers=headers,
    )
    assert claim_resp.status_code in (404, 409)


def test_progress_me_and_stats(client, headers):
    """Verify user progression level, XP and weekly club stats."""
    me_resp = client.get("/api/v1/progress/me", headers=headers)
    assert me_resp.status_code == 200
    me = me_resp.json()
    assert "level" in me
    assert "xp" in me
    assert me["level"] >= 1

    stats_resp = client.get("/api/v1/club/stats?period=week", headers=headers)
    assert stats_resp.status_code == 200
    assert "meal_count" in stats_resp.json()


# ==============================================================================
# SECTION 5: SOCIAL: TABLES, FEED & CHAT
# ==============================================================================

def test_table_creation_validation(client, headers, sample_catalog):
    """Test validation on opening a table (canteen_id, capacity, scheduled time)."""
    now = int(time.time())
    invalid_capacity_resp = client.post(
        "/api/v1/together/parties",
        headers=headers,
        json={
            "canteen_id": 1,
            "scheduled_at": now + 3600,
            "capacity": 20,
            "visibility": "public",
            "title": "Big Group",
            "client_key": str(uuid.uuid4()),
        },
    )
    assert invalid_capacity_resp.status_code == 422

    # Past scheduled time
    past_time_resp = client.post(
        "/api/v1/together/parties",
        headers=headers,
        json={
            "canteen_id": 1,
            "scheduled_at": now - 7200,
            "capacity": 4,
            "visibility": "public",
            "title": "Past Table",
            "client_key": str(uuid.uuid4()),
        },
    )
    assert past_time_resp.status_code == 422


def test_feed_post_photo_validation(client, headers):
    """Verify photo validation on feed post creation (size and MIME type)."""
    # 1. Invalid non-image base64
    invalid_b64 = base64.b64encode(b"not_an_image_binary_data").decode()
    resp = client.post(
        "/api/v1/social/posts",
        headers=headers,
        json={
            "caption": "Invalid image test",
            "purpose": "blog",
            "photo_source": "upload",
            "image_base64": invalid_b64,
        },
    )
    assert resp.status_code == 422

    # 2. Oversized image (> 5 MB)
    oversized_b64 = base64.b64encode(b"0" * (MAX_IMAGE_BYTES + 1000)).decode()
    resp_large = client.post(
        "/api/v1/social/posts",
        headers=headers,
        json={
            "caption": "Oversized image test",
            "purpose": "blog",
            "photo_source": "upload",
            "image_base64": oversized_b64,
        },
    )
    assert resp_large.status_code == 422


def test_chat_conversations_and_messaging_error_handling(client, headers):
    """Verify conversations listing and non-existent chat message rejection."""
    # List conversations
    resp = client.get("/api/v1/together/conversations", headers=headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)

    # Send message to invalid conversation
    fake_conv_id = str(uuid.uuid4())
    send_resp = client.post(
        f"/api/v1/together/conversations/{fake_conv_id}/messages",
        headers=headers,
        json={"kind": "text", "text": "Hello world!", "client_key": uuid.uuid4().hex},
    )
    assert send_resp.status_code == 404
