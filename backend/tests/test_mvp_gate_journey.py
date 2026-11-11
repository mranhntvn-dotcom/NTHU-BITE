"""MVP Gate End-to-End Integration Journey Test.

Specification: docs/ROADMAP.md ('18-24 November' MVP gate).
DECISIONS.md: Friendship = two active directed follows.

Journey:
1. Two synthetic accounts register (Alice and Bob) + third account (Charlie).
2. Browse Discover dishes (seeded catalog with canteens, dishes, nutrition).
3. Plan a meal in Planner (budget/nutrition calculation and daily plan saving).
4. Post on Social (public post and friends-only post).
5. Follow each other (friendship = two active directed follows; third account is not friend).
6. Create and join a Together table/party (third account rejected when capacity reached).
7. Log a shared meal (Eat Together session; third account rejected without mutual friendship).
8. Verify Memories and Streak update (third account rejected from session memories).
"""

import base64
import io
import time

import pytest
from PIL import Image

from app.core.config import settings
from app.modules.food.models import Canteen, CanteenLocation, Dish, DishNutrition, Shop
from app.modules.together.locations import receipts

API = "/api/v1"


def create_test_image_b64(color: tuple[int, int, int] = (220, 100, 50)) -> str:
    """Generate in-memory test JPEG base64."""
    buffer = io.BytesIO()
    Image.new("RGB", (100, 100), color=color).save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def register_account(client, username: str, display_name: str) -> dict:
    """Register a new synthetic user account and return headers with auth token and user ID."""
    res = client.post(
        f"{API}/auth/register",
        json={
            "username": username,
            "display_name": display_name,
            "password": "synthetic-password-12345",
        },
    )
    assert res.status_code == 201, f"Registration failed for {username}: {res.text}"
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me_res = client.get(f"{API}/auth/me", headers=headers)
    assert me_res.status_code == 200
    user_id = me_res.json()["id"]

    return {
        "username": username,
        "id": user_id,
        "token": token,
        "headers": headers,
    }


@pytest.fixture
def mvp_catalog(session_factory):
    """Seed campus canteens, locations, and dishes for the journey test."""
    with session_factory() as db:
        canteen = Canteen(
            id=1,
            name="[DEMO] Shuimu Canteen",
            area="North Campus",
            description="Main student cafeteria",
            source="mvp fixture",
            is_demo=True,
        )
        db.add(canteen)
        db.flush()

        location = CanteenLocation(
            canteen_id=1,
            latitude=24.795,
            longitude=120.993,
            radius_m=120,
            source="mvp test coordinates",
        )
        shop = Shop(
            id=1,
            canteen_id=1,
            name="[DEMO] Haofu Bento",
            source="mvp fixture",
            is_demo=True,
        )
        db.add_all([location, shop])
        db.flush()

        dish_1 = Dish(
            id=1,
            canteen_id=1,
            name="[DEMO] Grilled Pork Bento",
            price_twd=95,
            diet="omnivore",
            tags=["rice", "bento"],
            available=True,
            source="mvp fixture",
            is_demo=True,
        )
        dish_2 = Dish(
            id=2,
            canteen_id=1,
            name="[DEMO] Beef Noodle Soup",
            price_twd=120,
            diet="omnivore",
            tags=["noodles", "soup"],
            available=True,
            source="mvp fixture",
            is_demo=True,
        )
        dish_3 = Dish(
            id=3,
            canteen_id=1,
            name="[DEMO] Vegetable Tofu Rice",
            price_twd=65,
            diet="vegetarian",
            tags=["rice", "light"],
            available=True,
            source="mvp fixture",
            is_demo=True,
        )
        dish_4 = Dish(
            id=4,
            canteen_id=1,
            name="[DEMO] Fresh Soy Milk",
            price_twd=25,
            diet="vegan",
            tags=["drinks"],
            available=True,
            source="mvp fixture",
            is_demo=True,
        )
        db.add_all([dish_1, dish_2, dish_3, dish_4])
        db.flush()

        nutrition_1 = DishNutrition(
            dish_id=1, kcal=720, protein_g=32.0, carb_g=85.0, fat_g=24.0, is_demo=True
        )
        nutrition_2 = DishNutrition(
            dish_id=2, kcal=680, protein_g=36.0, carb_g=78.0, fat_g=22.0, is_demo=True
        )
        nutrition_3 = DishNutrition(
            dish_id=3, kcal=450, protein_g=18.0, carb_g=62.0, fat_g=12.0, is_demo=True
        )
        nutrition_4 = DishNutrition(
            dish_id=4, kcal=130, protein_g=8.0, carb_g=14.0, fat_g=4.0, is_demo=True
        )
        db.add_all([nutrition_1, nutrition_2, nutrition_3, nutrition_4])
        db.commit()


def test_mvp_gate_journey_complete_flow(
    client, session_factory, mvp_catalog, monkeypatch, tmp_path
):
    """Execute complete multi-agent MVP gate journey from Discover to Memories and Streak."""
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    receipts.values.clear()
    photo_b64 = create_test_image_b64()

    # -------------------------------------------------------------------------
    # 1. Accounts Registration: Alice, Bob, and a third account Charlie
    # -------------------------------------------------------------------------
    alice = register_account(client, "alice_mvp", "Alice Student")
    bob = register_account(client, "bob_mvp", "Bob Scholar")
    charlie = register_account(client, "charlie_mvp", "Charlie Outsider")

    assert alice["id"] != bob["id"] != charlie["id"]

    # -------------------------------------------------------------------------
    # 2. Discover: Browse and search food catalog
    # -------------------------------------------------------------------------
    # Alice checks canteens
    canteens_res = client.get(f"{API}/food/canteens", headers=alice["headers"])
    assert canteens_res.status_code == 200
    assert len(canteens_res.json()) >= 1
    assert canteens_res.json()[0]["id"] == 1

    # Bob searches dishes with filters
    dishes_res = client.get(
        f"{API}/food/dishes",
        headers=bob["headers"],
        params={"canteen_id": 1, "q": "Pork", "max_price_twd": 100},
    )
    assert dishes_res.status_code == 200
    dishes_data = dishes_res.json()
    assert dishes_data["total"] == 1
    assert dishes_data["items"][0]["name"] == "[DEMO] Grilled Pork Bento"
    assert dishes_data["items"][0]["price_twd"] == 95

    # -------------------------------------------------------------------------
    # 3. Planner: Plan daily nutrition and budget
    # -------------------------------------------------------------------------
    # Alice plans options within NT$ 150 budget
    planner_res = client.post(
        f"{API}/food/planner",
        headers=alice["headers"],
        json={"budget_twd": 150, "meals": 2, "mode": "balanced"},
    )
    assert planner_res.status_code == 200
    planner_options = planner_res.json()["options"]
    assert len(planner_options) >= 1
    assert planner_options[0]["total_twd"] <= 150

    # Alice saves daily plan for today
    plan_date = "2026-11-18"
    save_plan_res = client.put(
        f"{API}/food/plans/daily",
        headers=alice["headers"],
        json={
            "plan_date": plan_date,
            "budget_twd": 150,
            "dish_ids": [1, 4],
            "mode": "balanced",
            "meal_slots": [
                {"slot": "lunch", "dish_id": 1},
                {"slot": "snack", "dish_id": 4},
            ],
        },
    )
    assert save_plan_res.status_code == 200
    plan_body = save_plan_res.json()
    assert plan_body["total_twd"] == 120  # 95 + 25
    assert plan_body["total_kcal"] == 850  # 720 + 130
    assert plan_body["remaining_twd"] == 30

    # -------------------------------------------------------------------------
    # 4. Social: Create posts with different visibilities
    # -------------------------------------------------------------------------
    # Alice creates a public question post
    public_post_res = client.post(
        f"{API}/social/posts",
        headers=alice["headers"],
        json={
            "purpose": "question",
            "caption": "Who wants to eat lunch at Shuimu Canteen?",
            "visibility": "public",
        },
    )
    assert public_post_res.status_code == 201
    public_post_id = public_post_res.json()["id"]

    # Alice creates a friends-only post
    friends_post_res = client.post(
        f"{API}/social/posts",
        headers=alice["headers"],
        json={
            "purpose": "question",
            "caption": "Friends table invite for today!",
            "visibility": "friends",
        },
    )
    assert friends_post_res.status_code == 201
    friends_post_id = friends_post_res.json()["id"]

    # Before following, Bob and Charlie cannot view the friends-only post (404)
    friends_post_url = f"{API}/social/posts/{friends_post_id}"
    assert client.get(friends_post_url, headers=bob["headers"]).status_code == 404
    assert client.get(friends_post_url, headers=charlie["headers"]).status_code == 404

    # Both Bob and Charlie CAN view the public post
    public_post_url = f"{API}/social/posts/{public_post_id}"
    assert client.get(public_post_url, headers=bob["headers"]).status_code == 200
    assert client.get(public_post_url, headers=charlie["headers"]).status_code == 200

    # -------------------------------------------------------------------------
    # 5. Follow / Friendship: Reciprocal directed follows (DECISIONS.md)
    # -------------------------------------------------------------------------
    # Alice follows Bob
    follow_1 = client.post(f"{API}/social/follows/{bob['id']}", headers=alice["headers"])
    assert follow_1.status_code == 200
    assert follow_1.json()["following"] is True
    assert follow_1.json()["friend_status"] == "none"

    # One-way follow is NOT enough for friendship
    assert client.get(friends_post_url, headers=bob["headers"]).status_code == 404

    # Bob follows Alice back -> reciprocal active follows = friendship!
    follow_2 = client.post(f"{API}/social/follows/{alice['id']}", headers=bob["headers"])
    assert follow_2.status_code == 200
    assert follow_2.json()["following"] is True
    assert follow_2.json()["friend_status"] == "friends"

    # Now Bob is a friend and CAN read Alice's friends-only post
    assert client.get(friends_post_url, headers=bob["headers"]).status_code == 200

    # Third account Charlie is NOT a friend and is STILL rejected
    assert client.get(friends_post_url, headers=charlie["headers"]).status_code == 404

    # -------------------------------------------------------------------------
    # 6. Together Table (Party): Create, join, and enforce capacity
    # -------------------------------------------------------------------------
    # Alice creates a table with capacity = 2
    party_payload = {
        "title": "Bento Lovers Table",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 300,
        "capacity": 2,
        "client_key": "mvp-party-gate-001",
    }
    party_create_res = client.post(
        f"{API}/together/parties",
        headers=alice["headers"],
        json=party_payload,
    )
    assert party_create_res.status_code == 201
    party_id = party_create_res.json()["id"]

    # Bob joins the party
    party_join_res = client.post(
        f"{API}/together/parties/{party_id}/join",
        headers=bob["headers"],
    )
    assert party_join_res.status_code == 200
    assert party_join_res.json()["member_count"] == 2

    # Third account Charlie attempts to join, but capacity (2) is reached -> 409 Rejected
    charlie_join_res = client.post(
        f"{API}/together/parties/{party_id}/join",
        headers=charlie["headers"],
    )
    assert charlie_join_res.status_code == 409

    # Charlie attempts check-in to party he is not a member of -> 404 Rejected
    check_in_url = f"{API}/together/parties/{party_id}/check-in"
    assert client.post(check_in_url, headers=charlie["headers"]).status_code == 404

    # -------------------------------------------------------------------------
    # 7. Shared Meal (Eat Together Session) & Third Account Rejection
    # -------------------------------------------------------------------------
    # Third account Charlie tries to initiate session with Alice -> 403 (No mutual friendship)
    unauthorized_session_res = client.post(
        f"{API}/together/sessions",
        headers=charlie["headers"],
        json={"friend_id": alice["id"], "canteen_id": 1},
    )
    assert unauthorized_session_res.status_code == 403
    err_msg = unauthorized_session_res.json()["error"]["message"]
    assert "Mutual approved follows are required" in err_msg

    # Alice creates Together session with friend Bob
    session_res = client.post(
        f"{API}/together/sessions",
        headers=alice["headers"],
        json={"friend_id": bob["id"], "canteen_id": 1},
    )
    assert session_res.status_code == 201
    session_id = session_res.json()["id"]

    # Third account Charlie tries to accept Alice & Bob's session -> 404 Rejected
    charlie_accept_res = client.post(
        f"{API}/together/sessions/{session_id}/accept",
        headers=charlie["headers"],
    )
    assert charlie_accept_res.status_code == 404

    # Bob accepts the session
    bob_accept_res = client.post(
        f"{API}/together/sessions/{session_id}/accept",
        headers=bob["headers"],
    )
    assert bob_accept_res.status_code == 200
    assert bob_accept_res.json()["status"] == "accepted"

    # Both confirm location at Shuimu Canteen (lat: 24.795, lon: 120.993)
    loc_payload = {
        "method": "gps",
        "location": {"latitude": 24.795, "longitude": 120.993, "accuracy": 5},
    }
    confirm_alice = client.post(
        f"{API}/together/sessions/{session_id}/confirm",
        headers=alice["headers"],
        json=loc_payload,
    )
    assert confirm_alice.status_code == 200
    assert confirm_alice.json()["venue_locked"] is True

    confirm_bob = client.post(
        f"{API}/together/sessions/{session_id}/confirm",
        headers=bob["headers"],
        json=loc_payload,
    )
    assert confirm_bob.status_code == 200
    assert confirm_bob.json()["gps_ready"] is True

    # Both obtain capture tickets and log meal photos
    ticket_alice = client.post(
        f"{API}/capture/tickets",
        headers=alice["headers"],
        json={"purpose": "together", "session_id": session_id},
    ).json()["id"]
    photo_res_1 = client.post(
        f"{API}/together/sessions/{session_id}/photos",
        headers=alice["headers"],
        json={"capture_ticket": ticket_alice, "image_base64": photo_b64},
    )
    assert photo_res_1.status_code == 200
    assert photo_res_1.json()["status"] == "accepted"

    ticket_bob = client.post(
        f"{API}/capture/tickets",
        headers=bob["headers"],
        json={"purpose": "together", "session_id": session_id},
    ).json()["id"]
    photo_res_2 = client.post(
        f"{API}/together/sessions/{session_id}/photos",
        headers=bob["headers"],
        json={"capture_ticket": ticket_bob, "image_base64": photo_b64},
    )
    assert photo_res_2.status_code == 200
    completed_session = photo_res_2.json()
    assert completed_session["status"] == "completed"
    assert completed_session["credited"] is True
    assert len(completed_session["photos"]) == 2

    # -------------------------------------------------------------------------
    # 8. Streak and Memories Verification
    # -------------------------------------------------------------------------
    # Verify streak count updated for participants
    streaks_alice = client.get(f"{API}/together/streaks", headers=alice["headers"]).json()
    assert len(streaks_alice) >= 1
    assert any(s["partner_id"] == bob["id"] and s["count"] >= 1 for s in streaks_alice)

    streaks_bob = client.get(f"{API}/together/streaks", headers=bob["headers"]).json()
    assert len(streaks_bob) >= 1
    assert any(s["partner_id"] == alice["id"] and s["count"] >= 1 for s in streaks_bob)

    # Participant Alice can read session memories
    memories_res = client.get(
        f"{API}/together/sessions/{session_id}/memories",
        headers=alice["headers"],
    )
    assert memories_res.status_code == 200

    # Third account Charlie is rejected from viewing session memories -> 404
    charlie_memories = client.get(
        f"{API}/together/sessions/{session_id}/memories",
        headers=charlie["headers"],
    )
    assert charlie_memories.status_code == 404

    # Third account Charlie is rejected from viewing uploaded meal photos -> 404
    for photo in completed_session["photos"]:
        photo_url = f"{API}{photo['image_path']}"
        assert client.get(photo_url, headers=charlie["headers"]).status_code == 404
        # But participants CAN view them
        assert client.get(photo_url, headers=alice["headers"]).status_code == 200
        assert client.get(photo_url, headers=bob["headers"]).status_code == 200
