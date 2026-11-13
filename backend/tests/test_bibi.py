"""Bibi contract checks: synthetic migrated SQLite; provider transport is never live."""

import json
import subprocess

import httpx
import pytest

from app.modules.food import bibi
from app.modules.food.models import Canteen, Dish, DishNutrition


@pytest.fixture(autouse=True)
def isolated_bibi(client):
    # Until integration, mount the real router on the disposable test application.
    if not any(route.path == "/api/v1/food/bibi" for route in client.app.routes):
        client.app.include_router(bibi.router, prefix="/api/v1")
    client.app.dependency_overrides[bibi.get_bibi_settings] = lambda: bibi.BibiSettings(
        _env_file=None,
        enabled=False,
        api_key=None,
        model=None,
    )
    with bibi.bibi_limiter.lock:
        bibi.bibi_limiter.attempts.clear()
    with bibi.provider_limiter.lock:
        bibi.provider_limiter.attempts.clear()


@pytest.fixture
def menu(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Synthetic hall", area="Test", source="test", is_demo=True))
        db.flush()
        for id_, name, price, diet, tags, available in [
            (1, "Rice bowl", 60, "vegan", ["rice"], True),
            (2, "Egg noodles", 80, "vegetarian", ["noodles"], True),
            (3, "Chicken rice", 100, "omnivore", ["rice"], True),
            (4, "Sold out rice", 40, "vegan", ["rice"], False),
        ]:
            db.add(
                Dish(
                    id=id_,
                    canteen_id=1,
                    name=name,
                    price_twd=price,
                    diet=diet,
                    tags=tags,
                    available=available,
                    source="test",
                    is_demo=True,
                )
            )
        db.flush()
        db.add(DishNutrition(dish_id=1, kcal=400, protein_g=22, carb_g=65, fat_g=5))
        db.add(DishNutrition(dish_id=3, kcal=600, protein_g=35, carb_g=70, fat_g=18))
        db.commit()


def ask(client, headers, prompt, **extra):
    return client.post("/api/v1/food/bibi", headers=headers, json={"prompt": prompt, **extra})


def provider(client, monkeypatch, payload=None, status=200, timeout=False):
    client.app.dependency_overrides[bibi.get_bibi_settings] = lambda: bibi.BibiSettings(
        _env_file=None,
        enabled=True,
        api_key="synthetic-key",
        model="gemini-test-model",
    )
    calls = []

    def handle(request):
        calls.append(request)
        if timeout:
            raise httpx.ReadTimeout("synthetic", request=request)
        return httpx.Response(status, json=payload)

    real_client = httpx.Client
    monkeypatch.setattr(
        bibi,
        "provider_client",
        lambda: real_client(
            transport=httpx.MockTransport(handle),
            timeout=5,
            follow_redirects=False,
        ),
    )
    return calls


def generated(**changes):
    intent = {
        "diet": "any",
        "max_price_twd": None,
        "min_protein_g": None,
        "tag": None,
        "query": "",
        "order": "price_asc",
        "unsupported_constraints": [],
    }
    intent.update(changes)
    return {
        "candidates": [
            {"finishReason": "STOP", "content": {"parts": [{"text": json.dumps(intent)}]}}
        ]
    }


def test_bibi_requires_auth(client):
    assert ask(client, {}, "rice").status_code == 401


@pytest.mark.parametrize(
    "payload",
    [
        {"prompt": ""},
        {"prompt": " "},
        {"prompt": "x" * 501},
        {"prompt": "rice", "limit": 0},
        {"prompt": "rice", "limit": True},
        {"prompt": "rice", "user_id": "someone-else"},
    ],
)
def test_bibi_rejects_invalid_request(client, headers, payload):
    assert client.post("/api/v1/food/bibi", headers=headers, json=payload).status_code == 422


def test_local_catalog_filters_and_provenance(client, headers, menu):
    response = ask(client, headers, "I want vegan rice under NT$ 100").json()
    assert response["provider"] == "local"
    assert response["intent"]["max_price_twd"] == 99
    assert response["total"] == 1
    assert [dish["id"] for dish in response["dishes"]] == [1]
    assert response["dishes"][0]["kcal"] == 400
    assert response["dishes"][0]["is_demo"] is True
    assert response["warnings"]


@pytest.mark.parametrize(
    "prompt",
    [
        "peanut-free vegan rice",
        "gluten free rice",
        "not vegan",
        "rice under 0",
        "rice under 50.5",
        "rice and noodles",
        "低於100元的無花生飯",
    ],
)
def test_local_does_not_drop_unknown_or_unsupported_constraints(client, headers, menu, prompt):
    response = ask(client, headers, prompt).json()
    assert response["dishes"] == []
    assert response["intent"]["unsupported_constraints"]
    assert response["warnings"]


def test_no_match_and_result_limit(client, headers, menu):
    assert ask(client, headers, "vegan rice under 50").json()["total"] == 0
    page = ask(client, headers, "anything", limit=1).json()
    assert page["total"] == 3
    assert len(page["dishes"]) == 1


def test_gemini_cannot_relax_explicit_diet_or_price(client, headers, menu, monkeypatch):
    calls = provider(client, monkeypatch, generated())
    response = ask(client, headers, "vegan rice under 80").json()
    assert response["provider"] == "gemini"
    assert response["intent"]["diet"] == "vegan"
    assert response["intent"]["max_price_twd"] == 79
    assert [dish["id"] for dish in response["dishes"]] == [1]
    assert calls[0].url.host == "generativelanguage.googleapis.com"
    assert "key" not in calls[0].url.query.decode()
    assert calls[0].headers["x-goog-api-key"] == "synthetic-key"
    body = json.loads(calls[0].content)
    assert "tools" not in body
    assert body["generationConfig"]["responseMimeType"] == "application/json"
    assert "responseJsonSchema" in body["generationConfig"]
    assert "Synthetic hall" not in calls[0].content.decode()


@pytest.mark.parametrize("prompt", ["peanut free rice", "soft rice", "spicy rice"])
def test_known_unsupported_constraints_never_go_to_provider(
    client,
    headers,
    menu,
    monkeypatch,
    prompt,
):
    calls = provider(client, monkeypatch, generated())
    assert calls == []
    response = ask(client, headers, prompt).json()
    assert bool(response["dishes"]) == (prompt != "peanut free rice")  # soft: searched, warned


def test_gemini_interprets_a_request_but_only_returns_real_catalog(
    client, headers, menu, monkeypatch
):
    provider(client, monkeypatch, generated(diet="vegetarian", tag="noodles", max_price_twd=90))
    response = ask(client, headers, "A meatless noodle lunch for ninety dollars or less").json()
    assert response["provider"] == "gemini"
    assert [dish["id"] for dish in response["dishes"]] == [2]
    assert response["dishes"][0]["price_twd"] == 80


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"candidates": []},
        generated(price_twd=1),
        generated(max_price_twd=True),
        generated(tag="spicy"),
        generated(unsupported_constraints=["allergens"]),
        {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": "{}"}]}}]},
    ],
)
def test_bad_or_unsupported_model_output_does_not_invent_results(
    client,
    headers,
    menu,
    monkeypatch,
    payload,
):
    provider(client, monkeypatch, payload)
    response = ask(client, headers, "food with an unfamiliar requirement").json()
    assert response["dishes"] == []


@pytest.mark.parametrize("status,timeout", [(429, False), (500, False), (200, True)])
def test_provider_failure_uses_explicit_safe_local_fallback(
    client,
    headers,
    menu,
    monkeypatch,
    status,
    timeout,
):
    provider(client, monkeypatch, status=status, timeout=timeout)
    response = ask(client, headers, "vegan rice under 100").json()
    assert response["provider"] == "local"
    assert [dish["id"] for dish in response["dishes"]] == [1]
    assert response["warnings"]


def test_model_cannot_turn_unrecognized_prompt_into_broad_menu(client, headers, menu, monkeypatch):
    provider(client, monkeypatch, generated())
    response = ask(client, headers, "do something completely different").json()
    assert response["dishes"] == []


@pytest.mark.parametrize(
    "prompt",
    [
        "vegan rice under 0",
        "vegan rice under -10",
        "vegan rice under 50.5",
        "vegan rice under 4000",
        "vegan rice under 1",
        "rice with at least 0g protein",
        "rice with at least -5g protein",
        "rice with at least 20.5g protein",
        "rice with at least 301g protein",
    ],
)
def test_invalid_numeric_constraints_cannot_disappear_through_provider(
    client,
    headers,
    menu,
    monkeypatch,
    prompt,
):
    calls = provider(client, monkeypatch, generated())
    response = ask(client, headers, prompt).json()
    assert response["dishes"] == [], response
    assert response["intent"]["unsupported_constraints"], response
    assert calls == []


def test_valid_budget_with_sentence_comma_keeps_provider_and_ceiling(
    client,
    headers,
    menu,
    monkeypatch,
):
    calls = provider(client, monkeypatch, generated())
    response = ask(client, headers, "vegan rice under 100, please").json()
    assert response["provider"] == "gemini"
    assert response["intent"]["max_price_twd"] == 99
    assert [dish["id"] for dish in response["dishes"]] == [1]
    assert len(calls) == 1


def test_authenticated_rate_limit(client, headers):
    for _ in range(6):
        assert ask(client, headers, "rice").status_code == 200
    assert ask(client, headers, "rice").status_code == 429


def test_quantified_protein_budget_and_random_stay_inside_catalog(client, headers, menu):
    result = ask(client, headers, "random rice under 90 with at least 20g protein").json()
    assert result["intent"]["min_protein_g"] == 20
    assert result["intent"]["order"] == "random"
    assert [dish["id"] for dish in result["dishes"]] == [1]
    assert ask(client, headers, "at least 25g protein under 90").json()["dishes"] == []
    soft = ask(client, headers, "high protein under 90").json()  # soft: searched with a warning
    assert [dish["id"] for dish in soft["dishes"]] == [1, 2]


def test_provider_cannot_weaken_quantified_protein(client, headers, menu, monkeypatch):
    provider(client, monkeypatch, generated(min_protein_g=1))
    response = ask(client, headers, "at least 30g protein").json()
    assert [dish["id"] for dish in response["dishes"]] == [3]


@pytest.mark.parametrize(
    ("prompt", "names"),
    [
        ("chicken rice", ["Chicken rice"]),
        ("I want egg noodles", ["Egg noodles"]),
        ("cheap rice please", ["Rice bowl", "Chicken rice"]),
        ("something with chicken under 120", ["Chicken rice"]),
        ("beef noodles", []),
    ],
)
def test_local_reads_plain_words_as_a_name_search(client, headers, menu, prompt, names):
    """Ordinary words narrow by dish/canteen name instead of blocking the whole request."""
    response = ask(client, headers, prompt).json()
    assert [dish["name"] for dish in response["dishes"]] == names
    assert response["intent"]["unsupported_constraints"] == []


def test_blank_provider_settings_mean_local_only(monkeypatch):
    monkeypatch.setenv("BIBI_ENABLED", "true")
    monkeypatch.setenv("BIBI_API_KEY", "")
    monkeypatch.setenv("BIBI_MODEL", "")
    settings = bibi.BibiSettings(_env_file=None)
    assert settings.api_key is None and settings.model is None


def agy_settings(client, **extra):
    client.app.dependency_overrides[bibi.get_bibi_settings] = lambda: bibi.BibiSettings(
        _env_file=None, enabled=True, provider="agy", **extra
    )


def fake_agy(monkeypatch, intent=None, *, status="SUCCESS", returncode=0, stdout=None, exc=None):
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        if exc:
            raise exc
        out = stdout if stdout is not None else json.dumps(
            {"status": status, "structured_output": intent}
        )
        return subprocess.CompletedProcess(argv, returncode, out, "")

    monkeypatch.setattr(bibi.subprocess, "run", run)
    return calls


def story_intent(**changes):
    return generated(**changes) and json.loads(
        generated(**changes)["candidates"][0]["content"]["parts"][0]["text"]
    )


def test_agy_exam_story_returns_soup_free_of_warnings(client, headers, menu, monkeypatch):
    agy_settings(client)
    calls = fake_agy(
        monkeypatch,
        story_intent(diet="vegetarian", max_price_twd=100, tag="noodles", order="random"),
    )
    response = ask(
        client, headers, "Exam week is wrecking me, something warm and veggie, about 100"
    ).json()
    assert response["provider"] == "agy"
    assert [dish["id"] for dish in response["dishes"]] == [2]
    argv, kwargs = calls[0]
    assert isinstance(argv, list) and "--sandbox" in argv and "shell" not in kwargs
    assert argv[0] == "agy" and kwargs["timeout"] == 70


def test_agy_gym_story_with_allergens_returns_nothing(client, headers, menu, monkeypatch):
    agy_settings(client)
    fake_agy(
        monkeypatch,
        story_intent(diet="vegan", tag="rice", unsupported_constraints=["allergens", "spice"]),
    )
    response = ask(
        client, headers, "After the gym, allergic to peanuts, nothing too spicy"
    ).json()
    assert response["dishes"] == []
    assert any("allergens" in warning for warning in response["warnings"])


def test_agy_friend_story_searches_and_warns(client, headers, menu, monkeypatch):
    agy_settings(client)
    fake_agy(
        monkeypatch,
        story_intent(
            diet="vegan",
            max_price_twd=199,
            tag="noodles",
            unsupported_constraints=["location", "unrecognized"],
        ),
    )
    prompt = "My friend from Japan visits, vegan noodles near the gate"
    response = ask(client, headers, prompt).json()
    assert response["provider"] == "agy"
    assert response["dishes"] == []  # fixture has no vegan noodles; the search still ran
    assert any("location or opening hours" in warning for warning in response["warnings"])
    fake_agy(
        monkeypatch,
        story_intent(diet="vegan", tag="rice", unsupported_constraints=["location"]),
    )
    response = ask(client, headers, "vegan rice nearby").json()
    assert [dish["id"] for dish in response["dishes"]] == [1]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"returncode": 1},
        {"exc": subprocess.TimeoutExpired("agy", 70)},
        {"exc": FileNotFoundError()},
        {"stdout": "not json"},
        {"status": "ERROR", "intent": {}},
        {"intent": {"diet": "any"}},
    ],
)
def test_agy_failure_falls_back_to_local(client, headers, menu, monkeypatch, kwargs):
    agy_settings(client)
    fake_agy(monkeypatch, **kwargs)
    response = ask(client, headers, "vegan rice under 100").json()
    assert response["provider"] == "local"
    assert [dish["id"] for dish in response["dishes"]] == [1]
    assert "AI is unavailable. Results use the local parser only." in response["warnings"]


def test_agy_cannot_drop_a_local_allergen_and_invalid_numbers_stay_blocked(
    client, headers, menu, monkeypatch
):
    agy_settings(client)
    calls = fake_agy(monkeypatch, story_intent(diet="vegan", tag="rice"))
    response = ask(client, headers, "vegan rice without peanuts").json()
    assert response["dishes"] == []
    assert "allergens" in response["intent"]["unsupported_constraints"]
    assert ask(client, headers, "vegan rice under 0").json()["dishes"] == []
    assert len(calls) == 1


def test_soft_constraint_without_verifiable_filter_returns_nothing(
    client, headers, menu, monkeypatch
):
    agy_settings(client)
    fake_agy(monkeypatch, story_intent(unsupported_constraints=["unrecognized"]))
    response = ask(client, headers, "給我驚喜").json()
    assert response["dishes"] == []
    assert any(warning.startswith("No suggestions") for warning in response["warnings"])


def test_agy_settings_parse_and_blank_uses_default(monkeypatch):
    monkeypatch.setenv("BIBI_PROVIDER", "agy")
    monkeypatch.setenv("BIBI_AGY_MODEL", "")
    monkeypatch.setenv("BIBI_AGY_BIN", "/opt/agy")
    settings = bibi.BibiSettings(_env_file=None)
    assert settings.provider == "agy" and settings.agy_bin == "/opt/agy"
    assert settings.agy_model == "gemini-3.8-flash-low"
    monkeypatch.setenv("BIBI_AGY_MODEL", "Bad Model; rm")
    with pytest.raises(ValueError):
        bibi.BibiSettings(_env_file=None)
