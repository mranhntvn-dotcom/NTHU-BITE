"""Club uses disposable migrated databases and real authenticated API requests."""

from datetime import UTC, datetime

import pytest

from app.modules.food.models import Canteen, Dish, DishNutrition


@pytest.fixture
def catalog(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=81, name="[DEMO] Club Hall", area="Campus", source="test", is_demo=True))
        db.flush()
        db.add_all(
            [
                Dish(
                    id=n,
                    canteen_id=81,
                    name=f"[DEMO] Meal {n}",
                    price_twd=80,
                    diet="omnivore",
                    source="test",
                    is_demo=True,
                )
                for n in (811, 812)
            ]
        )
        db.flush()
        db.add(
            DishNutrition(dish_id=811, kcal=500, protein_g=20, carb_g=60, fat_g=15, is_demo=True)
        )
        db.commit()


def log(client, headers, key="meal-1", **changes):
    data = dict(client_key=key, dish_id=811, meal_date="2026-11-08", actual_spend_twd=95)
    data.update(changes)
    return client.post("/api/v1/club/meals", headers=headers, json=data)


@pytest.fixture
def clock(monkeypatch):
    # 2026-11-08 23:59 Taiwan; later assertions cross the local midnight.
    from app.modules.club import service

    value = [int(datetime(2026, 11, 8, 15, 59, tzinfo=UTC).timestamp())]
    monkeypatch.setattr(service, "now_seconds", lambda: value[0])
    return value


def other(client, name="clubother"):
    result = client.post(
        "/api/v1/auth/register", json={"username": name, "password": "synthetic-club-password"}
    ).json()
    return result, {"Authorization": f"Bearer {result['access_token']}"}


def test_club_requires_auth(client):
    for path in ("meals", "stats", "preferences", "leaderboard"):
        assert client.get(f"/api/v1/club/{path}").status_code == 401


def test_log_retry_snapshot_coverage_and_private_heatmap(
    client, headers, catalog, clock, session_factory
):
    created = log(client, headers)
    assert created.status_code == 201, created.text
    assert log(client, headers).json()["id"] == created.json()["id"]
    assert log(client, headers, actual_spend_twd=70).status_code == 409
    assert log(client, headers, "unknown", dish_id=812, actual_spend_twd=None).status_code == 201
    with session_factory() as db:
        db.get(Dish, 811).price_twd = 100
        db.get(DishNutrition, 811).kcal = 600
        db.commit()
    stats = client.get("/api/v1/club/stats", headers=headers).json()
    assert stats["meal_count"] == 2
    assert stats["actual_spend_twd"] == 95
    assert stats["spend_coverage"] == 1
    assert stats["catalog_estimate_twd"] == 160
    assert stats["known_kcal"] == 500
    assert stats["total_kcal"] is None
    assert stats["nutrition_coverage"] == 1
    assert stats["heatmap"][0]["meal_count"] == 2
    assert len(stats["trend"]) == 7
    _, outsider = other(client)
    assert client.get("/api/v1/club/meals", headers=outsider).json()["items"] == []
    assert client.get("/api/v1/club/stats", headers=outsider).json()["heatmap"] == []
    assert (
        client.delete(f"/api/v1/club/meals/{created.json()['id']}", headers=outsider).status_code
        == 404
    )
    assert (
        client.delete(f"/api/v1/club/meals/{created.json()['id']}", headers=headers).status_code
        == 204
    )
    assert log(client, headers).status_code == 409  # A deleted retry never recreates a meal.


def test_log_validation_and_server_day_credit_bound(client, headers, catalog, clock):
    assert log(client, headers, dish_id=99999).status_code == 422
    assert log(client, headers, meal_date="2026-11-09").status_code == 422
    assert log(client, headers, meal_date="2026-02-30").status_code == 422
    assert log(client, headers, actual_spend_twd=-1).status_code == 422
    for n in range(6):
        assert log(client, headers, f"meal-{n}", meal_date="2026-11-07").status_code == 201
    first_cp = client.get("/api/v1/club/stats", headers=headers).json()["cp"]
    assert first_cp == client.get("/api/v1/progress/me", headers=headers).json()["xp"]
    clock[0] += 120
    assert log(client, headers, "next-day", meal_date="2026-11-09").status_code == 201
    stats = client.get("/api/v1/club/stats?period=month", headers=headers).json()
    assert stats["cp"] == first_cp + 10
    assert stats["cp"] == client.get("/api/v1/progress/me", headers=headers).json()["xp"]
    assert len(stats["trend"]) == 30
    from app.modules.progression.rules import level_for_xp
    assert stats["level"] == level_for_xp(stats["cp"])


def test_leaderboard_opt_in_faculty_and_privacy(
    client, headers, account, catalog, clock, session_factory
):
    from app.modules.auth.models import User
    from app.modules.social.models import Block, Follow, Restriction

    target, target_headers = other(client)
    target_id = target["user"]["id"]
    viewer_id = account["user"]["id"]
    log(client, target_headers)
    assert (
        client.get("/api/v1/club/preferences", headers=target_headers).json()["leaderboard_opt_in"]
        is False
    )
    assert client.get("/api/v1/club/leaderboard", headers=headers).json()["items"] == []
    for auth in (headers, target_headers):
        assert (
            client.put(
                "/api/v1/club/preferences",
                headers=auth,
                json={"faculty": "Engineering", "leaderboard_opt_in": True},
            ).status_code
            == 200
        )
    with session_factory() as db:
        db.get(User, target_id).is_private = True
        db.commit()
    def board():
        return client.get("/api/v1/club/leaderboard?scope=faculty", headers=headers).json()[
            "items"
        ]
    assert target_id not in [r["user_id"] for r in board()]
    with session_factory() as db:
        db.add(Follow(owner_id=viewer_id, target_id=target_id, status="active"))
        db.commit()
    assert board()[0]["user_id"] == target_id
    for model in (Block, Restriction):
        with session_factory() as db:
            row = model(
                owner_id=target_id,
                target_id=viewer_id,
                **({"created_at": clock[0]} if model is Restriction else {}),
            )
            db.add(row)
            db.commit()
        assert target_id not in [r["user_id"] for r in board()]
        with session_factory() as db:
            db.delete(db.get(model, (target_id, viewer_id)))
            db.commit()
    client.put(
        "/api/v1/club/preferences",
        headers=target_headers,
        json={"faculty": "Arts", "leaderboard_opt_in": True},
    )
    assert target_id not in [r["user_id"] for r in board()]
