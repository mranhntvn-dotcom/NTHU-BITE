"""Contract tests for BITE Vision food recognition endpoint.

Specification: docs/features/SHARED-BITE-VISION.md (Sprint contract v1).
Black-box verification of POST /api/v1/vision/recognize via FastAPI TestClient.
"""

import base64
import io
import tempfile
from pathlib import Path

import pytest
from PIL import Image

from app.core.config import settings
from app.core.image_policy import MAX_IMAGE_BASE64_CHARS, MAX_IMAGE_BYTES
from app.modules.food.models import Canteen, Dish, DishNutrition

# The vision module does not exist on this branch yet; Codex implements it in parallel.
# importorskip ensures the test suite stays green until Codex merges.
vision_service = pytest.importorskip("app.modules.vision.service")


class FakeRecognizer:
    """Test seam fake recognizer implementing the contract in SHARED-BITE-VISION.md."""

    def __init__(
        self,
        predictions: list[tuple[int, float]] | None = None,
        threshold: float = 0.70,
        model_version: str = "bite-vision-2026-11-17",
    ):
        self.predictions = predictions if predictions is not None else []
        self.threshold = threshold
        self.model_version = model_version
        self.last_predicted_image: Image.Image | None = None

    def predict(self, image: Image.Image) -> list[tuple[int, float]]:
        self.last_predicted_image = image
        return list(self.predictions)


@pytest.fixture
def recognizer() -> FakeRecognizer:
    return FakeRecognizer()


@pytest.fixture(autouse=True)
def override_recognizer(client, recognizer: FakeRecognizer):
    """Override get_recognizer dependency as specified in the test seam contract."""
    client.app.dependency_overrides[vision_service.get_recognizer] = lambda: recognizer
    yield recognizer
    client.app.dependency_overrides.pop(vision_service.get_recognizer, None)


@pytest.fixture(autouse=True)
def ensure_vision_router(client):
    """Ensure the vision router is mounted if not already present in app routes."""
    if not any(route.path == "/api/v1/vision/recognize" for route in client.app.routes):
        try:
            from app.modules.vision.router import router as vision_router

            client.app.include_router(vision_router, prefix="/api/v1")
        except (ImportError, AttributeError):
            pass


@pytest.fixture(autouse=True)
def clear_vision_rate_limits():
    """Reset rate limiter state between tests."""
    for attr in ("vision_limiter", "recognize_limiter", "rate_limiter", "auth_limiter"):
        limiter = getattr(vision_service, attr, None)
        if limiter and hasattr(limiter, "lock") and hasattr(limiter, "attempts"):
            with limiter.lock:
                limiter.attempts.clear()


def make_image_base64(
    fmt: str = "JPEG",
    size: tuple[int, int] = (64, 64),
    color: tuple[int, int, int] = (255, 128, 0),
) -> str:
    """Generate in-memory image bytes encoded as base64."""
    buffer = io.BytesIO()
    image = Image.new("RGB", size, color=color)
    image.save(buffer, format=fmt)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


@pytest.fixture
def valid_image_b64() -> str:
    return make_image_base64("JPEG", (100, 100), (200, 100, 50))


@pytest.fixture
def sample_menu(session_factory):
    """Seed sample canteens and dishes with known nutrition in the test database."""
    with session_factory() as db:
        canteen_1 = Canteen(
            id=101,
            name="Shuimu Canteen",
            area="North",
            source="fixture",
            is_demo=True,
        )
        canteen_2 = Canteen(
            id=102,
            name="Xiao Chi Bu",
            area="South",
            source="fixture",
            is_demo=True,
        )
        db.add_all([canteen_1, canteen_2])
        db.flush()

        dish_1 = Dish(
            id=201,
            canteen_id=101,
            name="Braised Pork Rice",
            price_twd=85,
            diet="omnivore",
            tags=["rice"],
            available=True,
            source="fixture",
            is_demo=True,
        )
        dish_2 = Dish(
            id=202,
            canteen_id=101,
            name="Beef Noodle Soup",
            price_twd=140,
            diet="omnivore",
            tags=["noodle", "soup"],
            available=True,
            source="fixture",
            is_demo=True,
        )
        dish_3 = Dish(
            id=203,
            canteen_id=102,
            name="Steamed Dumplings",
            price_twd=75,
            diet="omnivore",
            tags=["dumpling"],
            available=True,
            source="fixture",
            is_demo=True,
        )
        dish_4 = Dish(
            id=204,
            canteen_id=101,
            name="Seasonal Vegetable",
            price_twd=40,
            diet="vegetarian",
            tags=["light"],
            available=False,  # Unavailable dish
            source="fixture",
            is_demo=True,
        )
        dish_5 = Dish(
            id=205,
            canteen_id=102,
            name="Soy Milk",
            price_twd=25,
            diet="vegan",
            tags=["drinks"],
            available=True,
            source="fixture",
            is_demo=True,
        )
        db.add_all([dish_1, dish_2, dish_3, dish_4, dish_5])
        db.flush()

        # Seed nutrition for dishes with known calories
        nutrition_1 = DishNutrition(
            dish_id=201,
            kcal=680,
            protein_g=22.0,
            carb_g=78.0,
            fat_g=28.0,
            is_demo=True,
        )
        nutrition_2 = DishNutrition(
            dish_id=202,
            kcal=750,
            protein_g=35.0,
            carb_g=85.0,
            fat_g=26.0,
            is_demo=True,
        )
        db.add_all([nutrition_1, nutrition_2])
        db.commit()


# ==============================================================================
# Authentication (401)
# ==============================================================================


def test_recognize_requires_authentication(client, valid_image_b64):
    """POST /api/v1/vision/recognize without session must return 401."""
    res = client.post("/api/v1/vision/recognize", json={"image_base64": valid_image_b64})
    assert res.status_code == 401
    assert "error" in res.json()


def test_recognize_rejects_invalid_token(client, valid_image_b64):
    """POST /api/v1/vision/recognize with invalid bearer token must return 401."""
    res = client.post(
        "/api/v1/vision/recognize",
        headers={"Authorization": "Bearer invalid-token-12345"},
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 401
    assert "error" in res.json()


# ==============================================================================
# Validation (422)
# ==============================================================================


def test_rejects_unknown_fields_with_422(client, headers, valid_image_b64):
    """Unknown body fields must be rejected with 422."""
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64, "unexpected_field": "disallowed"},
    )
    assert res.status_code == 422
    assert "error" in res.json()


def test_rejects_missing_image_field_with_422(client, headers):
    """Request without image_base64 must return 422."""
    res = client.post("/api/v1/vision/recognize", headers=headers, json={"venue_id": 101})
    assert res.status_code == 422
    assert "error" in res.json()


def test_rejects_bad_base64_with_422(client, headers):
    """Bad/corrupted base64 payload must return 422."""
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": "!!!not-valid-base64-payload###"},
    )
    assert res.status_code == 422
    assert "error" in res.json()


def test_rejects_non_image_bytes_with_422(client, headers):
    """Bytes that Pillow cannot open as JPEG/PNG/WebP must return 422."""
    text_payload = base64.b64encode(b"This is just plain text, definitely not an image.").decode(
        "ascii"
    )
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": text_payload},
    )
    assert res.status_code == 422
    assert "error" in res.json()


def test_rejects_unsupported_image_format_with_422(client, headers):
    """Image formats other than JPEG, PNG, WebP (e.g. GIF, BMP) must return 422."""
    buffer = io.BytesIO()
    Image.new("RGB", (32, 32), color="blue").save(buffer, format="GIF")
    gif_b64 = base64.b64encode(buffer.getvalue()).decode("ascii")

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": gif_b64},
    )
    assert res.status_code == 422
    assert "error" in res.json()


# ==============================================================================
# Size Limits (413)
# ==============================================================================


def test_rejects_oversize_base64_string_with_413(client, headers):
    """Base64 string exceeding MAX_IMAGE_BASE64_CHARS must return 413."""
    oversize_payload = "A" * (MAX_IMAGE_BASE64_CHARS + 10)
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": oversize_payload},
    )
    assert res.status_code == 413
    assert "error" in res.json()


def test_rejects_oversize_decoded_bytes_with_413(client, headers):
    """Decoded image payload exceeding MAX_IMAGE_BYTES (5 MB) must return 413."""
    large_raw = b"0" * (MAX_IMAGE_BYTES + 1024)
    large_b64 = base64.b64encode(large_raw).decode("ascii")
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": large_b64},
    )
    assert res.status_code == 413
    assert "error" in res.json()


# ==============================================================================
# Rate Limit (429 after 20 calls/min)
# ==============================================================================


def test_rate_limit_enforced_after_20_requests_per_minute(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Contract: More than 20 requests per minute per user returns 429."""
    recognizer.predictions = [(201, 0.90)]

    for _ in range(20):
        res = client.post(
            "/api/v1/vision/recognize",
            headers=headers,
            json={"image_base64": valid_image_b64},
        )
        assert res.status_code == 200, f"Expected 200 but got {res.status_code}: {res.text}"

    # 21st request from the same user within the minute must be throttled
    blocked = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert blocked.status_code == 429
    assert "error" in blocked.json()

    # A different user has their own rate limit bucket and should succeed
    other_user_res = client.post(
        "/api/v1/auth/register",
        json={
            "username": "distinct_user_vision",
            "display_name": "Distinct User",
            "password": "synthetic-test-password-2",
        },
    )
    assert other_user_res.status_code == 201
    other_headers = {"Authorization": f"Bearer {other_user_res.json()['access_token']}"}

    res_other = client.post(
        "/api/v1/vision/recognize",
        headers=other_headers,
        json={"image_base64": valid_image_b64},
    )
    assert res_other.status_code == 200


# ==============================================================================
# Model Availability (503 when no model loaded)
# ==============================================================================


def test_service_unavailable_503_when_no_model_available(client, headers, valid_image_b64):
    """When no recognizer model is loaded and no override is present, must return 503."""
    # Remove the dependency override so the service attempts real model loading
    client.app.dependency_overrides.pop(vision_service.get_recognizer, None)

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 503
    payload = res.json()
    assert "error" in payload
    assert "Food recognition is not available yet." in payload["error"]["message"]


# ==============================================================================
# Response Shape and Database Field Provenance (200)
# ==============================================================================


def test_successful_recognition_response_shape(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Verify 200 response shape and candidate types."""
    recognizer.predictions = [(201, 0.88)]
    recognizer.threshold = 0.70

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    data = res.json()

    assert data["status"] == "ok"
    assert data["model_version"] == recognizer.model_version
    assert isinstance(data["candidates"], list)
    assert len(data["candidates"]) == 1

    candidate = data["candidates"][0]
    assert candidate["dish_id"] == 201
    assert candidate["name"] == "Braised Pork Rice"
    assert candidate["venue"] == "Shuimu Canteen"
    assert candidate["price_twd"] == 85
    assert candidate["kcal"] == 680
    assert isinstance(candidate["confidence"], float)
    assert 0.0 <= candidate["confidence"] <= 1.0


def test_values_taken_from_db_row_even_if_model_lies(
    client, headers, valid_image_b64, session_factory, recognizer
):
    """Candidate details (name, venue, price, kcal) must come strictly from the DB row."""
    with session_factory() as db:
        canteen = Canteen(
            id=777,
            name="True Canteen Name",
            area="North",
            source="fixture",
            is_demo=True,
        )
        db.add(canteen)
        db.flush()

        dish = Dish(
            id=888,
            canteen_id=777,
            name="Authentic Dish Name",
            price_twd=199,
            diet="omnivore",
            available=True,
            source="fixture",
            is_demo=True,
        )
        db.add(dish)
        db.flush()

        nutrition = DishNutrition(
            dish_id=888,
            kcal=950,
            protein_g=40.0,
            carb_g=110.0,
            fat_g=30.0,
            is_demo=True,
        )
        db.add(nutrition)
        db.commit()

    # Recognizer only outputs dish_id and confidence; it cannot dictate prices or names
    recognizer.predictions = [(888, 0.95)]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    candidate = res.json()["candidates"][0]

    assert candidate["dish_id"] == 888
    assert candidate["name"] == "Authentic Dish Name"
    assert candidate["venue"] == "True Canteen Name"
    assert candidate["price_twd"] == 199
    assert candidate["kcal"] == 950


def test_candidate_kcal_is_null_when_dish_has_no_nutrition_record(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Dishes without a DishNutrition row must return kcal: null."""
    # Dish 203 has no nutrition row in sample_menu
    recognizer.predictions = [(203, 0.92)]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    candidate = res.json()["candidates"][0]
    assert candidate["dish_id"] == 203
    assert candidate["kcal"] is None


# ==============================================================================
# Candidates Filtering, Renormalization, Ranking (Max 3, Sorted Desc)
# ==============================================================================


def test_max_3_candidates_sorted_descending(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """API must return at most 3 candidates, sorted by confidence descending."""
    recognizer.predictions = [
        (205, 0.15),
        (201, 0.45),
        (203, 0.25),
        (202, 0.15),
    ]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    candidates = res.json()["candidates"]

    assert len(candidates) == 3
    confidences = [c["confidence"] for c in candidates]
    assert confidences == sorted(confidences, reverse=True)
    assert candidates[0]["dish_id"] == 201
    assert candidates[1]["dish_id"] == 203


def test_unavailable_and_missing_dishes_dropped_and_renormalized(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Missing or available=False dish IDs must be dropped and remaining scores renormalized."""
    # Dish 201 is available (weight 0.40)
    # Dish 202 is available (weight 0.20)
    # Dish 204 is available=False (weight 0.20) -> dropped
    # Dish 99999 does not exist in DB (weight 0.20) -> dropped
    # Remaining weights sum to 0.40 + 0.20 = 0.60
    # Renormalized: dish 201 -> 0.40 / 0.60 = 0.6667, dish 202 -> 0.20 / 0.60 = 0.3333
    recognizer.predictions = [
        (201, 0.40),
        (204, 0.20),
        (99999, 0.20),
        (202, 0.20),
    ]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    candidates = res.json()["candidates"]

    assert len(candidates) == 2
    ids = [c["dish_id"] for c in candidates]
    assert 204 not in ids
    assert 99999 not in ids

    assert candidates[0]["dish_id"] == 201
    assert candidates[0]["confidence"] == pytest.approx(0.40 / 0.60, abs=1e-3)
    assert candidates[1]["dish_id"] == 202
    assert candidates[1]["confidence"] == pytest.approx(0.20 / 0.60, abs=1e-3)


def test_single_remaining_candidate_renormalizes_to_one(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """When only one valid candidate remains after drops, its score renormalizes to 1.0."""
    recognizer.predictions = [
        (201, 0.50),
        (204, 0.30),  # unavailable
        (99999, 0.20),  # missing
    ]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    candidates = res.json()["candidates"]

    assert len(candidates) == 1
    assert candidates[0]["dish_id"] == 201
    assert candidates[0]["confidence"] == pytest.approx(1.0, abs=1e-4)


# ==============================================================================
# Venue Filtering
# ==============================================================================


def test_venue_id_filter_drops_other_venues_and_renormalizes(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """With venue_id specified, only dishes from that canteen remain."""
    # Dish 201 and 202 are from canteen 101 (Shuimu)
    # Dish 203 is from canteen 102 (Xiao Chi Bu)
    recognizer.predictions = [
        (201, 0.50),
        (203, 0.30),
        (202, 0.20),
    ]

    # Filter to canteen 102 (Xiao Chi Bu)
    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64, "venue_id": 102},
    )
    assert res.status_code == 200
    candidates = res.json()["candidates"]

    assert len(candidates) == 1
    assert candidates[0]["dish_id"] == 203
    assert candidates[0]["venue"] == "Xiao Chi Bu"
    assert candidates[0]["confidence"] == pytest.approx(1.0, abs=1e-4)


def test_venue_id_with_no_matching_dishes_returns_unsure_empty(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """When venue_id filters out all candidates, status must be unsure with empty list."""
    # Predictions only contain dishes from canteen 101
    recognizer.predictions = [(201, 0.80), (202, 0.20)]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64, "venue_id": 102},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "unsure"
    assert data["candidates"] == []


# ==============================================================================
# Status: OK vs Unsure Around Threshold
# ==============================================================================


def test_status_ok_when_top_confidence_meets_threshold(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Top confidence >= threshold yields status='ok'."""
    recognizer.threshold = 0.75
    recognizer.predictions = [(201, 0.75)]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_status_unsure_when_top_confidence_below_threshold(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Top confidence < threshold yields status='unsure'."""
    recognizer.threshold = 0.75
    recognizer.predictions = [(201, 0.749)]

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "unsure"
    # Candidates are still returned so client can offer confirmation options
    assert len(res.json()["candidates"]) == 1


def test_empty_predictions_returns_unsure_empty_list(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Empty model predictions return status='unsure' and candidates=[]."""
    recognizer.predictions = []

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "unsure"
    assert data["candidates"] == []


def test_all_candidates_dropped_returns_unsure_empty_list(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """When all predicted candidates are invalid/unavailable, status is unsure and candidates=[]."""
    recognizer.predictions = [(204, 0.60), (99999, 0.40)]  # 204 unavailable, 99999 missing

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "unsure"
    assert data["candidates"] == []


# ==============================================================================
# Data URI Prefix Handling
# ==============================================================================


@pytest.mark.parametrize("mime", ["image/jpeg", "image/png", "image/webp"])
def test_data_uri_prefix_accepted(
    client, headers, valid_image_b64, sample_menu, recognizer, mime
):
    """Data URI prefix like data:image/jpeg;base64,... must be accepted without error."""
    recognizer.predictions = [(201, 0.90)]
    prefixed = f"data:{mime};base64,{valid_image_b64}"

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": prefixed},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


# ==============================================================================
# Privacy: In-Memory Processing and No Disk Writes
# ==============================================================================


def test_image_processed_in_memory_and_never_written_to_disk(
    client, headers, valid_image_b64, sample_menu, recognizer
):
    """Privacy rule: decoded image is processed in memory and never written to disk."""
    recognizer.predictions = [(201, 0.95)]

    media_dir = Path(settings.media_directory).resolve()
    media_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.gettempdir()).resolve()

    def directory_snapshot(directory: Path) -> set[str]:
        if not directory.exists():
            return set()
        return {p.name for p in directory.iterdir() if p.is_file()}

    media_before = directory_snapshot(media_dir)
    tmp_before = directory_snapshot(tmp_dir)

    res = client.post(
        "/api/v1/vision/recognize",
        headers=headers,
        json={"image_base64": valid_image_b64},
    )
    assert res.status_code == 200

    media_after = directory_snapshot(media_dir)
    tmp_after = directory_snapshot(tmp_dir)

    new_media_files = media_after - media_before
    new_tmp_files = tmp_after - tmp_before

    assert not new_media_files, f"Unexpected files written to media directory: {new_media_files}"
    # Verify no image files were leaked to temporary folder
    image_leaks = {f for f in new_tmp_files if f.endswith((".jpg", ".jpeg", ".png", ".webp"))}
    assert not image_leaks, f"Image files leaked to temp dir: {image_leaks}"

    # Also verify recognizer received a PIL Image instance
    assert recognizer.last_predicted_image is not None
    assert isinstance(recognizer.last_predicted_image, Image.Image)
