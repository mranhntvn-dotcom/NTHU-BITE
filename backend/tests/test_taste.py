from datetime import date, timedelta

from app.modules.club.models import MealLog
from app.modules.food.models import Canteen, Dish, DishNutrition
from app.modules.food.taste import build_profile, field_of, reasons, vendor_of

TODAY = date.today()


def seed(db, user_id):
    db.add(Canteen(id=1, name="Hall", area="Campus", description="", source="test"))
    db.flush()
    rows = [
        (1, "[Curry House] Pork Curry", "Category: rice | Cuisine: Japanese", 90, 750, 28),
        (2, "[Curry House] Chicken Curry", "Category: rice | Cuisine: Japanese", 95, 720, 34),
        (3, "[Noodle Bar] Beef Noodles", "Category: noodles | Cuisine: Taiwanese", 120, 680, 36),
        (4, "[Tea Spot] Milk Tea", "Category: drinks | Cuisine: Taiwanese", 50, 350, 4),
    ]
    for dish_id, name, description, price, kcal, protein in rows:
        db.add(Dish(id=dish_id, canteen_id=1, name=name, description=description,
                    price_twd=price, diet="omnivore", tags=[], source="test"))
        db.add(DishNutrition(dish_id=dish_id, kcal=kcal, protein_g=protein, carb_g=80,
                             fat_g=20, is_demo=True))
        db.flush()
    for index, (dish_id, days_ago) in enumerate([(1, 1), (1, 5), (2, 9)]):
        db.add(MealLog(id=f"log-{index}", user_id=user_id, client_key=f"k{index}",
                       dish_id=dish_id, meal_date=(TODAY - timedelta(days=days_ago)).isoformat(),
                       snapshot={}, created_at=index))
    db.commit()


def test_parsers():
    assert vendor_of("[Ginzeng] Chicken Fried Rice") == "Ginzeng"
    assert vendor_of("[DEMO] Ramen") is None
    assert field_of("Vendor: X | Category: Rice | Cuisine: Thai", "Category") == "rice"


def test_history_drives_affinity_recency_and_reasons(session_factory, account):
    with session_factory() as db:
        user_id = account["user"]["id"]
        seed(db, user_id)
        profile = build_profile(db, user_id, today=TODAY)
        dishes = {d.id: d for d in db.query(Dish).all()}
        assert profile.meals_logged == 3
        assert 1 in profile.recent_dish_ids  # eaten yesterday
        # Same stall/category/cuisine as the history beats an unrelated dish.
        assert profile.affinity(dishes[2]) > profile.affinity(dishes[3]) > 0
        # Yesterday's dish is penalised so the planner rotates.
        assert profile.affinity(dishes[1]) < profile.affinity(dishes[2])
        assert "you often eat at Curry House" in reasons([dishes[2]], profile)
        assert "something new: Noodle Bar" in reasons([dishes[3]], profile)


def test_new_user_has_neutral_taste(session_factory, account):
    with session_factory() as db:
        profile = build_profile(db, account["user"]["id"])
        assert profile.vector == {} and profile.meals_logged == 0


def test_planner_endpoint_personalises_and_explains(client, headers, session_factory, account):
    with session_factory() as db:
        seed(db, account["user"]["id"])
    body = client.post("/api/v1/food/planner", headers=headers,
                       json={"budget_twd": 130, "meals": 1}).json()
    first = body["options"][0]
    assert first["dishes"][0]["id"] == 2  # liked stall, not the dish eaten yesterday, not a drink
    assert "Why:" in first["explanation"]
    assert all(d["id"] != 4 for option in body["options"] for d in option["dishes"])


def test_planner_endpoint_accepts_named_slots(client, headers, session_factory, account):
    with session_factory() as db:
        seed(db, account["user"]["id"])
    body = client.post("/api/v1/food/planner", headers=headers,
                       json={"budget_twd": 300, "slots": ["lunch", "dinner"]}).json()
    assert body["meals"] == 2
    assert body["options"][0]["meal_slots"] == ["lunch", "dinner"]
    assert body["options"][0]["explanation"].startswith("Lunch + dinner")
    assert client.post("/api/v1/food/planner", headers=headers,
                       json={"budget_twd": 300, "slots": ["lunch", "lunch"]}).status_code == 422
    assert client.post("/api/v1/food/planner", headers=headers,
                       json={"budget_twd": 300, "slots": ["snack"]}).status_code == 422
