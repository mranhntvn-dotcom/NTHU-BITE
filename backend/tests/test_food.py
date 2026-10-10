import pytest

from app.modules.food.models import Canteen, Dish


@pytest.fixture
def catalog(session_factory):
    with session_factory() as db:
        db.add_all([
            Canteen(id=1, name="[DEMO] Test venue", area="Synthetic", source="test fixture",
                    is_demo=True),
            Canteen(id=2, name="[DEMO] Other venue", area="Synthetic", source="test fixture",
                    is_demo=True),
        ])
        db.flush()
        db.add_all([
            Dish(id=1, canteen_id=1, name="[DEMO] Rice", price_twd=60, diet="vegan",
                 tags=["rice"], source="test fixture", is_demo=True),
            Dish(id=2, canteen_id=1, name="[DEMO] Noodles", price_twd=80, diet="vegetarian",
                 tags=["noodles"], source="test fixture", is_demo=True),
            Dish(id=3, canteen_id=2, name="[DEMO] Bowl", price_twd=100, diet="omnivore",
                 tags=["comfort"], source="test fixture", is_demo=True),
            Dish(id=4, canteen_id=1, name="[DEMO] Unavailable", price_twd=40, diet="vegan",
                 available=False, tags=[], source="test fixture", is_demo=True),
        ])
        db.commit()


def test_food_requires_auth(client):
    assert client.get("/api/v1/food/canteens").status_code == 401
    assert client.get("/api/v1/food/dishes").status_code == 401
    assert client.post("/api/v1/food/planner", json={"budget_twd": 100}).status_code == 401


def test_empty_catalog_is_honest(client, headers):
    assert client.get("/api/v1/food/canteens", headers=headers).json() == []
    assert client.get("/api/v1/food/dishes", headers=headers).json()["total"] == 0
    response = client.post("/api/v1/food/planner", headers=headers, json={"budget_twd": 100})
    assert response.status_code == 200
    assert response.json()["options"] == []
    assert response.json()["no_match_reason"]


def test_db_catalog_search_diet_budget_and_provenance(client, headers, catalog):
    page = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"q": "Rice", "diet": "vegan", "max_price_twd": 60, "canteen_id": 1},
    ).json()
    assert page["total"] == 1
    assert page["items"][0]["id"] == 1
    assert page["items"][0]["is_demo"] is True
    assert page["items"][0]["canteen"]["is_demo"] is True
    assert page["items"][0]["source"] == "test fixture"


def test_pagination_filters_and_unavailable_food(client, headers, catalog):
    first = client.get("/api/v1/food/dishes", headers=headers, params={"limit": 2}).json()
    second = client.get(
        "/api/v1/food/dishes", headers=headers, params={"limit": 2, "offset": 2},
    ).json()
    assert first["total"] == 3
    assert [d["id"] for d in first["items"]] == [1, 2]
    assert [d["id"] for d in second["items"]] == [3]
    assert client.get(
        "/api/v1/food/dishes", headers=headers, params={"diet": "vegetarian"},
    ).json()["total"] == 2


def test_search_wildcards_are_literal_and_unknown_canteen_is_empty(client, headers, catalog):
    for query in ("%", "_", "' OR 1=1 --"):
        assert client.get(
            "/api/v1/food/dishes", headers=headers, params={"q": query},
        ).json()["total"] == 0
    assert client.get(
        "/api/v1/food/dishes", headers=headers, params={"canteen_id": 999},
    ).json()["total"] == 0


def test_planner_uses_server_prices_and_hard_filters(client, headers, catalog):
    result = client.post(
        "/api/v1/food/planner", headers=headers,
        json={"budget_twd": 140, "meals": 2, "diet": "vegetarian",
              "preferred_tags": ["rice"]},
    )
    assert result.status_code == 200
    option = result.json()["options"][0]
    assert [d["id"] for d in option["dishes"]] == [1, 2]
    assert option["total_twd"] == 140
    assert option["remaining_twd"] == 0
    assert option["preference_matches"] == 1
    assert client.post(
        "/api/v1/food/planner", headers=headers,
        json={"budget_twd": 140, "prices": [1, 1]},
    ).status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"budget_twd": 0}, {"budget_twd": 3001}, {"budget_twd": 100.5},
        {"budget_twd": True}, {"budget_twd": 100, "meals": 4},
        {"budget_twd": 100, "diet": "unknown"},
        {"budget_twd": 100, "preferred_tags": ["calories"]},
    ],
)
def test_planner_validation(client, headers, payload):
    assert client.post("/api/v1/food/planner", headers=headers, json=payload).status_code == 422


@pytest.mark.parametrize(
    "params", [{"limit": 0}, {"offset": -1}, {"q": "x" * 101}, {"diet": "bad"}],
)
def test_discover_validation(client, headers, params):
    assert client.get("/api/v1/food/dishes", headers=headers, params=params).status_code == 422


def test_exact_no_match_budget_and_canteen_filter(client, headers, catalog):
    result = client.post(
        "/api/v1/food/planner", headers=headers,
        json={"budget_twd": 139, "meals": 2, "canteen_id": 1},
    ).json()
    assert result["options"] == []
    assert result["no_match_reason"]
    result = client.post(
        "/api/v1/food/planner", headers=headers,
        json={"budget_twd": 140, "meals": 2, "canteen_id": 1},
    ).json()
    assert result["options"][0]["total_twd"] == 140
