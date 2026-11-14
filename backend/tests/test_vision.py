"""Synthetic unit/API coverage; independent contract tests belong to Antigravity."""

import base64
import json
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi import HTTPException
from PIL import Image

from app.modules.food.models import Canteen, Dish, DishNutrition


def image_payload(format="PNG"):
    buffer = BytesIO()
    Image.new("RGB", (32, 48), (255, 0, 128)).save(buffer, format=format)
    return {"image_base64": base64.b64encode(buffer.getvalue()).decode("ascii")}


def test_preprocessing_shape_dtype_and_normalization():
    from app.modules.vision.service import preprocess

    result = preprocess(Image.new("RGB", (320, 480), (255, 0, 128)))
    assert result.shape == (1, 3, 224, 224)
    assert result.dtype == np.float32
    expected = (np.array([1, 0, 128 / 255]) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    np.testing.assert_allclose(result[0, :, 100, 100], expected, rtol=1e-6)


def test_preprocessing_exif_rotation_rgb_and_center_crop():
    from app.modules.vision.service import preprocess

    image = Image.new("RGB", (512, 256), "black")
    image.paste("white", (144, 0, 368, 256))
    image.getexif()[274] = 6
    rotated = image.transpose(Image.Transpose.ROTATE_270)
    np.testing.assert_array_equal(preprocess(image), preprocess(rotated))
    assert preprocess(Image.new("L", (256, 256), 128)).shape == (1, 3, 224, 224)
    center = preprocess(image)[0, :, 112, 112]
    assert np.all(center > 2)


def test_head_softmax_is_stable_and_maps_columns_to_dish_ids(tmp_path, monkeypatch):
    from app.modules.vision import service

    (tmp_path / "backbone.onnx").write_bytes(b"session is replaced in this unit test")
    np.savez(tmp_path / "head.npz", W=np.array([[1000, 1001]]), b=np.zeros(2))
    labels = [{"label": "rice", "dish_id": 42}, {"label": "soup", "dish_id": 7}]
    (tmp_path / "labels.json").write_text(json.dumps(labels))
    (tmp_path / "metrics.json").write_text('{"threshold": 0.8, "model_version": "synthetic"}')
    session = SimpleNamespace(
        get_inputs=lambda: [SimpleNamespace(name="image")],
        run=lambda *_: [np.ones((1, 1), dtype=np.float32)],
    )
    calls = []

    def load(*args, **kwargs):
        calls.append(args)
        return session

    monkeypatch.setattr(service.ort, "InferenceSession", load)
    monkeypatch.setattr(service, "_recognizer", None)
    monkeypatch.setenv("BITE_VISION_MODEL_DIR", str(tmp_path))
    with ThreadPoolExecutor(max_workers=8) as pool:
        recognizers = list(pool.map(lambda _: service.get_recognizer(), range(16)))
    assert len(calls) == 1
    assert all(row is recognizers[0] for row in recognizers)
    recognizer = recognizers[0]
    assert recognizer.model_version == "synthetic"
    assert recognizer.threshold == 0.8
    predictions = dict(recognizer.predict(Image.new("RGB", (32, 32))))
    assert predictions[7] == pytest.approx(0.7310586)
    assert sum(predictions.values()) == pytest.approx(1)


def test_missing_files_are_503_and_retry_is_possible(tmp_path, monkeypatch):
    from app.modules.vision import service

    monkeypatch.setenv("BITE_VISION_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(service, "_recognizer", None)
    with pytest.raises(HTTPException) as error:
        service.get_recognizer()
    assert error.value.status_code == 503
    assert error.value.detail == "Food recognition is not available yet."
    assert service._recognizer is None


def test_missing_model_endpoint_uses_error_envelope(client, headers, tmp_path, monkeypatch):
    from app.modules.vision import service

    monkeypatch.setenv("BITE_VISION_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(service, "_recognizer", None)
    result = client.post("/api/v1/vision/recognize", headers=headers, json=image_payload())
    assert result.status_code == 503
    assert result.json() == {"error": {
        "code": "503", "message": "Food recognition is not available yet.",
    }}


def test_invalid_artifacts_are_unavailable(tmp_path, monkeypatch):
    from app.modules.vision import service

    monkeypatch.setenv("BITE_VISION_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(service, "_recognizer", None)
    (tmp_path / "backbone.onnx").write_bytes(b"corrupt")
    (tmp_path / "labels.json").write_text('[{"label": "rice", "dish_id": 1}]')
    np.savez(tmp_path / "head.npz", W=np.array([[float("nan")]]), b=np.zeros(1))
    with pytest.raises(HTTPException) as error:
        service.get_recognizer()
    assert error.value.status_code == 503


@pytest.fixture
def vision_catalog(session_factory):
    with session_factory() as db:
        db.add_all([
            Canteen(id=101, name="Synthetic venue", area="Test", source="test"),
            Canteen(id=102, name="Other venue", area="Test", source="test"),
        ])
        db.flush()
        for identifier in range(1, 6):
            db.add(Dish(
                id=identifier, canteen_id=102 if identifier == 3 else 101,
                name=f"Catalog dish {identifier}", price_twd=60 + identifier,
                diet="omnivore", available=identifier != 4, source="test",
            ))
        db.flush()
        db.add(DishNutrition(dish_id=1, kcal=650, protein_g=10, carb_g=20, fat_g=5))
        db.commit()


@pytest.fixture
def fake_vision(client):
    from app.modules.vision.router import vision_limiter
    from app.modules.vision.service import get_recognizer

    recognizer = SimpleNamespace(
        model_version="synthetic", threshold=0.6,
        predict=lambda image: [(999, 0.4), (4, 0.2), (1, 0.2), (3, 0.1), (2, 0.1)],
    )
    with vision_limiter.lock:
        vision_limiter.attempts.clear()
    client.app.dependency_overrides[get_recognizer] = lambda: recognizer
    yield recognizer
    client.app.dependency_overrides.pop(get_recognizer)
    with vision_limiter.lock:
        vision_limiter.attempts.clear()


def test_catalog_mapping_filtering_and_renormalization(
    client, headers, vision_catalog, fake_vision,
):
    response = client.post("/api/v1/vision/recognize", headers=headers, json=image_payload())
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "unsure"
    candidates = result["candidates"]
    assert [row["dish_id"] for row in candidates] == [1, 2, 3]
    assert [row["confidence"] for row in candidates] == pytest.approx([0.5, 0.25, 0.25])
    assert candidates[0] == {
        "dish_id": 1, "name": "Catalog dish 1", "venue": "Synthetic venue",
        "price_twd": 61, "kcal": 650, "confidence": pytest.approx(0.5),
    }
    assert candidates[1]["kcal"] is None
    assert result["model_version"] == "synthetic"


def test_venue_filter_and_threshold_boundary(client, headers, vision_catalog, fake_vision):
    fake_vision.threshold = 0.2
    payload = image_payload()
    payload["venue_id"] = 101
    result = client.post("/api/v1/vision/recognize", headers=headers, json=payload).json()
    assert result["status"] == "ok"
    assert [row["dish_id"] for row in result["candidates"]] == [1, 2]
    assert sum(row["confidence"] for row in result["candidates"]) == pytest.approx(1)
    payload["venue_id"] = 999
    result = client.post("/api/v1/vision/recognize", headers=headers, json=payload).json()
    assert result["status"] == "unsure" and result["candidates"] == []


@pytest.mark.parametrize("venue_id", [2**63, -(2**63) - 1])
def test_vision_venue_id_cannot_overflow_sqlite(client, headers, fake_vision, venue_id):
    response = client.post("/api/v1/vision/recognize", headers=headers,
                           json={**image_payload(), "venue_id": venue_id})
    assert response.status_code == 422


@pytest.mark.parametrize("probability,status", [(0.749, "unsure"), (0.75, "ok")])
def test_status_uses_raw_probability_before_renormalization(
    client, headers, vision_catalog, fake_vision, probability, status,
):
    fake_vision.threshold = 0.75
    fake_vision.predict = lambda image: [(1, probability)]
    response = client.post("/api/v1/vision/recognize", headers=headers, json=image_payload())
    assert response.status_code == 200
    result = response.json()
    assert result["candidates"][0]["confidence"] == 1
    assert result["status"] == status


def test_top_three_uses_full_eligible_mass(client, headers, vision_catalog, fake_vision):
    fake_vision.predict = lambda image: [(1, 0.4), (2, 0.3), (3, 0.2), (5, 0.1)]
    result = client.post(
        "/api/v1/vision/recognize", headers=headers, json=image_payload(),
    ).json()
    assert [row["confidence"] for row in result["candidates"]] == pytest.approx([0.4, 0.3, 0.2])


@pytest.mark.parametrize("format", ["JPEG", "PNG", "WEBP"])
def test_image_formats_and_data_uri(client, headers, fake_vision, format):
    payload = image_payload(format)
    payload["image_base64"] = f"data:image/{format.lower()};base64," + payload["image_base64"]
    assert client.post(
        "/api/v1/vision/recognize", headers=headers, json=payload,
    ).status_code == 200


@pytest.mark.parametrize("value", ["!not base64!", "eA==", "", "data:image/png;base64,!"])
def test_bad_images_are_422(client, headers, fake_vision, value):
    response = client.post(
        "/api/v1/vision/recognize", headers=headers, json={"image_base64": value},
    )
    assert response.status_code == 422
    assert "message" in response.json()["error"]


@pytest.mark.parametrize("size", [(1, 100000), (100000, 1), (8, 8), (20, 200)])
def test_thin_or_tiny_images_are_422(client, headers, fake_vision, size):
    buffer = BytesIO()
    Image.new("RGB", size).save(buffer, format="PNG")
    response = client.post("/api/v1/vision/recognize", headers=headers,
                           json={"image_base64": base64.b64encode(buffer.getvalue()).decode()})
    assert response.status_code == 422


def test_auth_unknown_fields_size_limits_and_rate(client, headers, fake_vision):
    from app.core.image_policy import MAX_IMAGE_BASE64_CHARS, MAX_IMAGE_BYTES

    endpoint = "/api/v1/vision/recognize"
    assert client.post(endpoint, json=image_payload()).status_code == 401
    assert client.post(
        endpoint, headers=headers, json={**image_payload(), "user_id": "untrusted"},
    ).status_code == 422
    for value in (
        "x" * (MAX_IMAGE_BASE64_CHARS + 1),
        base64.b64encode(b"x" * (MAX_IMAGE_BYTES + 1)).decode(),
    ):
        response = client.post(endpoint, headers=headers, json={"image_base64": value})
        assert response.status_code == 413
    responses = [client.post(endpoint, headers=headers, json=image_payload()) for _ in range(21)]
    assert responses[-1].status_code == 429
    assert any(row.status_code == 200 for row in responses)
