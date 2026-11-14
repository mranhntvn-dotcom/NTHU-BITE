import pytest

from app.modules.food.models import Canteen, Dish, DishNutrition


def test_planner_modes_and_nutrition_optimization(client, headers, session_factory):
    with session_factory() as db:
        canteen = Canteen(
            id=10, name="[DEMO] Nutrition Canteen", area="Campus", source="test", is_demo=True
        )
        db.add(canteen)
        db.flush()
        # Dish 101: Cheap, lower cal, high carb
        d1 = Dish(
            id=101, canteen_id=10, name="[DEMO] Steamed Bun", price_twd=30,
            diet="omnivore", tags=["comfort"], source="test", is_demo=True,
        )
        # Dish 102: Expensive, high protein
        d2 = Dish(
            id=102, canteen_id=10, name="[DEMO] Chicken Breast", price_twd=120,
            diet="omnivore", tags=["light"], source="test", is_demo=True,
        )
        # Dish 103: Moderate price, high cal (survival efficiency)
        d3 = Dish(
            id=103, canteen_id=10, name="[DEMO] Fried Rice Box", price_twd=70,
            diet="omnivore", tags=["rice"], source="test", is_demo=True,
        )
        db.add_all([d1, d2, d3])
        db.flush()
        db.add_all([
            DishNutrition(
                dish_id=101, kcal=220, protein_g=6.0, carb_g=45.0, fat_g=2.0, is_demo=True
            ),
            DishNutrition(
                dish_id=102, kcal=380, protein_g=48.0, carb_g=5.0, fat_g=8.0, is_demo=True
            ),
            DishNutrition(
                dish_id=103, kcal=850, protein_g=22.0, carb_g=110.0, fat_g=32.0, is_demo=True
            ),
        ])
        db.commit()

    # 1. Budget Mode: cheapest dish (101 at NT$ 30)
    res_budget = client.post(
        "/api/v1/food/planner",
        headers=headers,
        json={"budget_twd": 200, "meals": 1, "mode": "budget"},
    ).json()
    assert res_budget["options"][0]["dishes"][0]["id"] == 101
    assert res_budget["options"][0]["total_twd"] == 30

    # 2. Nutrition Mode: highest protein dish (102 with 48g protein)
    res_nut = client.post(
        "/api/v1/food/planner",
        headers=headers,
        json={"budget_twd": 200, "meals": 1, "mode": "nutrition"},
    ).json()
    assert res_nut["options"][0]["dishes"][0]["id"] == 102
    assert res_nut["options"][0]["total_protein_g"] == 48.0

    # 3. Survival Mode: highest kcal/TWD efficiency (103 with 850 kcal / 70 NT$ = 12.1 kcal/NT$)
    res_surv = client.post(
        "/api/v1/food/planner",
        headers=headers,
        json={"budget_twd": 200, "meals": 1, "mode": "survival"},
    ).json()
    assert res_surv["options"][0]["dishes"][0]["id"] == 103
    assert res_surv["options"][0]["total_kcal"] == 850
    assert "end-of-month saver" in res_surv["options"][0]["explanation"].lower()

    # 4. Target Calories Mode: target 800 kcal
    res_cal = client.post(
        "/api/v1/food/planner",
        headers=headers,
        json={"budget_twd": 200, "meals": 1, "mode": "calories", "target_kcal": 800},
    ).json()
    assert res_cal["options"][0]["dishes"][0]["id"] == 103


def test_daily_plan_schedule_crud_lifecycle(client, headers, session_factory):
    with session_factory() as db:
        canteen = Canteen(
            id=20, name="[DEMO] Schedule Canteen", area="Campus", source="test", is_demo=True
        )
        db.add(canteen)
        db.flush()
        d1 = Dish(
            id=201, canteen_id=20, name="[DEMO] Morning Egg Toast", price_twd=45,
            diet="vegetarian", tags=["light"], source="test", is_demo=True,
        )
        d2 = Dish(
            id=202, canteen_id=20, name="[DEMO] Lunch Bento", price_twd=95,
            diet="omnivore", tags=["rice"], source="test", is_demo=True,
        )
        db.add_all([d1, d2])
        db.flush()
        db.add_all([
            DishNutrition(
                dish_id=201, kcal=280, protein_g=12.0, carb_g=30.0, fat_g=10.0, is_demo=True
            ),
            DishNutrition(
                dish_id=202, kcal=620, protein_g=30.0, carb_g=80.0, fat_g=18.0, is_demo=True
            ),
        ])
        db.commit()

    # Initial get: no plan for date
    res = client.get("/api/v1/food/plans/daily", headers=headers, params={"date": "2026-10-15"})
    assert res.status_code == 200
    assert res.json() is None

    # Save daily plan
    save_payload = {
        "plan_date": "2026-10-15",
        "budget_twd": 180,
        "dish_ids": [201, 202],
        "mode": "balanced",
        "meal_slots": [
            {"slot": "breakfast", "dish_id": 201},
            {"slot": "lunch", "dish_id": 202},
        ],
    }
    save_res = client.put("/api/v1/food/plans/daily", headers=headers, json=save_payload)
    assert save_res.status_code == 200
    plan_data = save_res.json()
    assert plan_data["plan_date"] == "2026-10-15"
    assert plan_data["total_twd"] == 140
    assert plan_data["remaining_twd"] == 40
    assert plan_data["total_kcal"] == 900
    assert plan_data["total_protein_g"] == 42.0
    assert len(plan_data["meal_slots"]) == 2
    assert plan_data["meal_slots"][0]["slot"] == "breakfast"
    assert plan_data["meal_slots"][0]["dish"]["id"] == 201
    assert plan_data["meal_slots"][1]["slot"] == "lunch"
    assert plan_data["meal_slots"][1]["dish"]["id"] == 202

    # Get scheduled summary
    summary_res = client.get(
        "/api/v1/food/plans/schedule",
        headers=headers,
        params={"start_date": "2026-10-01", "end_date": "2026-10-31"},
    )
    assert summary_res.status_code == 200
    summaries = summary_res.json()
    assert len(summaries) >= 1
    assert any(s["date"] == "2026-10-15" and s["total_twd"] == 140 for s in summaries)

    # Delete daily plan
    del_res = client.delete(
        "/api/v1/food/plans/daily", headers=headers, params={"date": "2026-10-15"}
    )
    assert del_res.status_code == 204

    # Verify deleted
    verify_res = client.get(
        "/api/v1/food/plans/daily", headers=headers, params={"date": "2026-10-15"}
    )
    assert verify_res.status_code == 200
    assert verify_res.json() is None


def test_daily_plan_counts_a_dish_eaten_at_two_meals(client, headers, session_factory):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Synthetic canteen", area="Test", source="fixture"))
        db.flush()
        db.add(Dish(id=1, canteen_id=1, name="Rice", price_twd=70,
                    diet="vegan", source="fixture"))
        db.flush()
        db.add(DishNutrition(dish_id=1, kcal=600, protein_g=20, carb_g=80, fat_g=10))
        db.commit()
    response = client.put("/api/v1/food/plans/daily", headers=headers, json={
        "plan_date": "2026-11-14", "budget_twd": 200, "dish_ids": [1, 1],
        "meal_slots": [{"slot": "lunch", "dish_id": 1}, {"slot": "dinner", "dish_id": 1}],
    })
    assert response.status_code == 200, response.text
    plan = response.json()
    assert (plan["total_twd"], plan["remaining_twd"]) == (140, 60)
    assert (plan["total_kcal"], plan["total_protein_g"],
            plan["total_carb_g"], plan["total_fat_g"]) == (1200, 40, 160, 20)
    saved = client.get("/api/v1/food/plans/daily", headers=headers,
                       params={"date": "2026-11-14"}).json()
    assert len(saved["meal_slots"]) == 2 and saved["total_twd"] == 140


@pytest.mark.parametrize("method", ["get", "delete", "put"])
def test_daily_plan_rejects_impossible_calendar_dates(client, headers, session_factory, method):
    kwargs = {"headers": headers}
    if method == "put":
        with session_factory() as db:
            db.add(Canteen(id=1, name="Synthetic canteen", area="Test", source="fixture"))
            db.flush()
            db.add(Dish(id=1, canteen_id=1, name="Rice", price_twd=70,
                        diet="vegan", source="fixture"))
            db.commit()
        kwargs["json"] = {"plan_date": "2026-02-30", "budget_twd": 200, "dish_ids": [1]}
    else:
        kwargs["params"] = {"date": "2026-02-30"}
    response = getattr(client, method)("/api/v1/food/plans/daily", **kwargs)
    assert response.status_code == 422


@pytest.mark.parametrize("start,end", [
    ("2026-02-30", "2026-03-01"),
    ("2026-03-01", "2026-03-32"),
    ("2026-03-02", "2026-03-01"),
    ("2026-03-01", "2026-05-03"),
])
def test_schedule_rejects_invalid_or_overlong_date_ranges(client, headers, start, end):
    response = client.get("/api/v1/food/plans/schedule", headers=headers,
                          params={"start_date": start, "end_date": end})
    assert response.status_code == 422


def test_schedule_accepts_the_planner_window(client, headers):
    response = client.get("/api/v1/food/plans/schedule", headers=headers,
                          params={"start_date": "2026-10-30", "end_date": "2026-12-04"})
    assert response.status_code == 200


def test_daily_plan_rejects_dish_ids_that_overflow_sqlite(client, headers):
    response = client.put("/api/v1/food/plans/daily", headers=headers, json={
        "plan_date": "2026-11-14", "budget_twd": 200, "dish_ids": [2**63],
    })
    assert response.status_code == 422
