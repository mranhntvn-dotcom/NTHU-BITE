import base64
import binascii
import math
import os
import warnings
from io import BytesIO
from pathlib import Path
from threading import Lock
from typing import Protocol

import numpy as np
import onnxruntime as ort
from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import TypeAdapter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.image_policy import MAX_IMAGE_BASE64_CHARS, MAX_IMAGE_BYTES
from app.modules.food.models import Dish
from app.modules.vision.schemas import Candidate, ModelLabel, ModelMetadata, RecognizeResponse

MODEL_UNAVAILABLE = "Food recognition is not available yet."
DEFAULT_MODEL_DIR = Path(__file__).resolve().parents[3] / "models" / "bite-vision"
_load_lock = Lock()
_recognizer = None


class Recognizer(Protocol):
    model_version: str
    threshold: float

    def predict(self, image: Image.Image) -> list[tuple[int, float]]: ...


def decode_image(encoded: str) -> Image.Image:
    if encoded.startswith("data:image/"):
        header, separator, encoded = encoded.partition(",")
        if not separator or not header.endswith(";base64"):
            raise HTTPException(422, "Provide a valid JPEG, PNG or WebP image.")
    if len(encoded) > MAX_IMAGE_BASE64_CHARS:
        raise HTTPException(413, "Image is too large.")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise HTTPException(422, "Provide a valid JPEG, PNG or WebP image.") from None
    if len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Image is too large.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(raw)) as source:
                if source.format not in {"JPEG", "PNG", "WEBP"}:
                    raise ValueError("Unsupported image format")
                # preprocess scales the short side to 256, so a thin strip would grow to gigabytes.
                short, long = sorted(source.size)
                if short < 16 or long > 8 * short:
                    raise ValueError("Unusable image shape")
                source.load()
                # copy() retains EXIF for preprocessing, without retaining the input stream.
                return source.copy()
    except (UnidentifiedImageError, OSError, ValueError,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, "Provide a valid JPEG, PNG or WebP image.") from None


def preprocess(image: Image.Image) -> np.ndarray:
    image = ImageOps.exif_transpose(image).convert("RGB")
    width, height = image.size
    scale = 256 / min(width, height)
    width, height = int(width * scale), int(height * scale)
    image = image.resize((width, height), Image.Resampling.BILINEAR)
    left, top = (width - 224) // 2, (height - 224) // 2
    pixels = np.asarray(image.crop((left, top, left + 224, top + 224)), dtype=np.float32) / 255
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    return np.ascontiguousarray(((pixels - mean) / std).transpose(2, 0, 1)[None])


def head_probabilities(embedding: np.ndarray, weights: np.ndarray, bias: np.ndarray) -> np.ndarray:
    logits = np.asarray(embedding, dtype=np.float64).reshape(1, -1) @ weights + bias
    logits -= logits.max(axis=1, keepdims=True)
    probabilities = np.exp(logits)
    return (probabilities / probabilities.sum(axis=1, keepdims=True))[0]


class OnnxRecognizer:
    def __init__(self, directory: Path):
        required = [directory / name for name in ("backbone.onnx", "head.npz", "labels.json")]
        if not all(path.is_file() for path in required):
            raise FileNotFoundError("Missing recognition artifacts")
        self.labels = TypeAdapter(list[ModelLabel]).validate_json(required[2].read_bytes())
        ids = [label.dish_id for label in self.labels]
        names = [label.label for label in self.labels]
        if not ids or len(set(ids)) != len(ids) or len(set(names)) != len(names):
            raise ValueError("Labels must map uniquely to dishes")
        with np.load(required[1], allow_pickle=False) as head:
            self.weights = np.asarray(head["W"], dtype=np.float64)
            self.bias = np.asarray(head["b"], dtype=np.float64)
        if (self.weights.ndim != 2 or self.weights.shape[0] == 0
                or self.weights.shape[1] != len(ids) or self.bias.shape != (len(ids),)
                or not np.isfinite(self.weights).all() or not np.isfinite(self.bias).all()):
            raise ValueError("Invalid head dimensions or values")
        metadata_path = directory / "metrics.json"
        metadata = (ModelMetadata.model_validate_json(metadata_path.read_bytes())
                    if metadata_path.is_file() else ModelMetadata())
        self.threshold, self.model_version = metadata.threshold, metadata.model_version
        options = ort.SessionOptions()
        options.enable_profiling = False
        # Keep inference local; no model/image telemetry or on-disk profiling.
        ort.disable_telemetry_events()
        self.session = ort.InferenceSession(
            str(required[0]), sess_options=options, providers=["CPUExecutionProvider"],
        )
        inputs = self.session.get_inputs()
        if len(inputs) != 1:
            raise ValueError("Backbone must have one image input")
        self.input_name = inputs[0].name

    def predict(self, image: Image.Image) -> list[tuple[int, float]]:
        embedding = self.session.run(None, {self.input_name: preprocess(image)})[0]
        probabilities = head_probabilities(embedding, self.weights, self.bias)
        if not np.isfinite(probabilities).all():
            raise ValueError("Invalid model probabilities")
        return [(label.dish_id, float(probabilities[index]))
                for index, label in enumerate(self.labels)]


def get_recognizer() -> Recognizer:
    """FastAPI override seam; cache only a successfully loaded model, under one lock."""
    global _recognizer
    with _load_lock:
        if _recognizer is None:
            try:
                directory = Path(os.environ.get("BITE_VISION_MODEL_DIR", DEFAULT_MODEL_DIR))
                _recognizer = OnnxRecognizer(directory)
            except Exception:
                # Local artifacts can be absent/incompatible; never expose paths or internals.
                raise HTTPException(503, MODEL_UNAVAILABLE) from None
        return _recognizer


def recognize(
    db: Session, image: Image.Image, recognizer: Recognizer, venue_id: int | None,
) -> RecognizeResponse:
    if venue_id is not None and not -(2**63) <= venue_id <= 2**63 - 1:
        raise HTTPException(422, "Invalid venue ID")
    try:
        predictions = recognizer.predict(image)
    except Exception:
        raise HTTPException(503, MODEL_UNAVAILABLE) from None
    # Model scores are trusted artifacts, but reject invalid mass defensively.
    scores = {}
    for dish_id, probability in predictions:
        if math.isfinite(probability) and probability > 0:
            scores[dish_id] = scores.get(dish_id, 0.0) + probability
    query = select(Dish).where(Dish.id.in_(scores), Dish.available.is_(True))
    if venue_id is not None:
        query = query.where(Dish.canteen_id == venue_id)
    dishes = list(db.scalars(query).unique())
    total = math.fsum(scores[dish.id] for dish in dishes)
    dishes.sort(key=lambda dish: (-scores[dish.id], dish.id))
    candidates = [Candidate(
        dish_id=dish.id, name=dish.name, venue=dish.canteen.name,
        price_twd=dish.price_twd, kcal=dish.kcal, confidence=scores[dish.id] / total,
    ) for dish in dishes[:3]] if total > 0 else []
    return RecognizeResponse(
        status=("ok" if candidates and scores[candidates[0].dish_id] >= recognizer.threshold
                else "unsure"),
        candidates=candidates, model_version=recognizer.model_version,
    )
