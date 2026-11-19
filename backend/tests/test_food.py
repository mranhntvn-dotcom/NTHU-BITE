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


def test_sorting_options_and_deterministic_order(client, headers, catalog):
    default_page = client.get("/api/v1/food/dishes", headers=headers).json()
    assert [d["id"] for d in default_page["items"]] == [1, 2, 3]

    id_page = client.get("/api/v1/food/dishes", headers=headers, params={"sort_by": "id"}).json()
    assert [d["id"] for d in id_page["items"]] == [1, 2, 3]

    asc_page = client.get(
        "/api/v1/food/dishes", headers=headers, params={"sort_by": "price_asc"},
    ).json()
    assert [d["id"] for d in asc_page["items"]] == [1, 2, 3]
    assert [d["price_twd"] for d in asc_page["items"]] == [60, 80, 100]

    desc_page = client.get(
        "/api/v1/food/dishes", headers=headers, params={"sort_by": "price_desc"},
    ).json()
    assert [d["id"] for d in desc_page["items"]] == [3, 2, 1]
    assert [d["price_twd"] for d in desc_page["items"]] == [100, 80, 60]

    name_page = client.get(
        "/api/v1/food/dishes", headers=headers, params={"sort_by": "name"},
    ).json()
    assert [d["name"] for d in name_page["items"]] == [
        "[DEMO] Bowl", "[DEMO] Noodles", "[DEMO] Rice",
    ]
    assert [d["id"] for d in name_page["items"]] == [3, 2, 1]


def test_sorting_tie_breaking_with_equal_values(client, headers, session_factory):
    with session_factory() as db:
        db.add(
            Canteen(id=10, name="[DEMO] Tie Venue", area="Synthetic", source="test", is_demo=True)
        )
        db.flush()
        db.add_all([
            Dish(id=103, canteen_id=10, name="[DEMO] Beta", price_twd=50, diet="omnivore",
                 tags=[], source="test", is_demo=True),
            Dish(id=101, canteen_id=10, name="[DEMO] Alpha", price_twd=50, diet="omnivore",
                 tags=[], source="test", is_demo=True),
            Dish(id=102, canteen_id=10, name="[DEMO] Alpha", price_twd=50, diet="omnivore",
                 tags=[], source="test", is_demo=True),
        ])
        db.commit()

    price_asc = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"canteen_id": 10, "sort_by": "price_asc"},
    ).json()
    assert [d["id"] for d in price_asc["items"]] == [101, 102, 103]

    price_desc = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"canteen_id": 10, "sort_by": "price_desc"},
    ).json()
    assert [d["id"] for d in price_desc["items"]] == [101, 102, 103]

    name_order = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"canteen_id": 10, "sort_by": "name"},
    ).json()
    assert [d["id"] for d in name_order["items"]] == [101, 102, 103]


def test_tag_filtering(client, headers, catalog):
    rice_page = client.get("/api/v1/food/dishes", headers=headers, params={"tag": "rice"}).json()
    assert rice_page["total"] == 1
    assert rice_page["items"][0]["id"] == 1
    assert "rice" in rice_page["items"][0]["tags"]

    noodles_page = client.get(
        "/api/v1/food/dishes", headers=headers, params={"tag": "noodles"},
    ).json()
    assert noodles_page["total"] == 1
    assert noodles_page["items"][0]["id"] == 2

    comfort_page = client.get(
        "/api/v1/food/dishes", headers=headers, params={"tag": "comfort"},
    ).json()
    assert comfort_page["total"] == 1
    assert comfort_page["items"][0]["id"] == 3

    soup_page = client.get("/api/v1/food/dishes", headers=headers, params={"tag": "soup"}).json()
    assert soup_page["total"] == 0
    assert soup_page["items"] == []


def test_price_range_filtering(client, headers, catalog):
    min_only = client.get(
        "/api/v1/food/dishes", headers=headers, params={"min_price_twd": 70},
    ).json()
    assert min_only["total"] == 2
    assert [d["id"] for d in min_only["items"]] == [2, 3]

    max_only = client.get(
        "/api/v1/food/dishes", headers=headers, params={"max_price_twd": 70},
    ).json()
    assert max_only["total"] == 1
    assert [d["id"] for d in max_only["items"]] == [1]

    bounded = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"min_price_twd": 60, "max_price_twd": 80},
    ).json()
    assert bounded["total"] == 2
    assert [d["id"] for d in bounded["items"]] == [1, 2]

    no_match = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"min_price_twd": 81, "max_price_twd": 99},
    ).json()
    assert no_match["total"] == 0
    assert no_match["items"] == []


def test_price_range_and_query_validation(client, headers, catalog):
    crossed_price = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={"min_price_twd": 100, "max_price_twd": 50},
    )
    assert crossed_price.status_code == 422
    assert crossed_price.json()["error"]["message"] == "Minimum price cannot exceed maximum price"

    for bad_params in [
        {"min_price_twd": 0},
        {"min_price_twd": 3001},
        {"sort_by": "unsupported"},
        {"tag": "unsupported"},
    ]:
        assert client.get(
            "/api/v1/food/dishes", headers=headers, params=bad_params,
        ).status_code == 422


def test_combined_filtering_sorting_and_pagination(client, headers, catalog):
    first_page = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={
            "diet": "vegetarian", "max_price_twd": 100, "sort_by": "price_desc",
            "limit": 1, "offset": 0,
        },
    ).json()
    assert first_page["total"] == 2
    assert len(first_page["items"]) == 1
    assert first_page["items"][0]["id"] == 2
    assert first_page["items"][0]["price_twd"] == 80

    second_page = client.get(
        "/api/v1/food/dishes", headers=headers,
        params={
            "diet": "vegetarian", "max_price_twd": 100, "sort_by": "price_desc",
            "limit": 1, "offset": 1,
        },
    ).json()
    assert second_page["total"] == 2
    assert len(second_page["items"]) == 1
    assert second_page["items"][0]["id"] == 1
    assert second_page["items"][0]["price_twd"] == 60


def test_single_dish_lookup(client, headers, catalog):
    assert client.get("/api/v1/food/dishes/1", headers=headers).json()["id"] == 1
    assert client.get("/api/v1/food/dishes/999999", headers=headers).status_code == 404
    assert client.get("/api/v1/food/dishes/0", headers=headers).status_code == 422
    assert client.get("/api/v1/food/dishes/1").status_code == 401
