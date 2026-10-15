"""Private local image adapter; decode, bound, strip metadata, re-encode."""
import base64
import binascii
import io
import re
import uuid
import warnings
from pathlib import Path

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings


def media_path(key: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32}\.jpg", key):
        raise HTTPException(404, "Photo unavailable")
    return Path(settings.media_directory).resolve() / key


def save_image(encoded: str, *, aspect_ratio: float | None = None) -> str:
    try:
        raw = base64.b64decode(encoded, validate=True)
        if not raw or len(raw) > 2_000_000:
            raise ValueError("Photo must be at most 2 MB")
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as source:
                if (source.format not in {"JPEG", "PNG"}
                        or source.width * source.height > 16_000_000):
                    raise ValueError("Use a JPEG or PNG photo below 16 megapixels")
                source.verify()
            with Image.open(io.BytesIO(raw)) as source:
                photo = ImageOps.exif_transpose(source).convert("RGB")
                if aspect_ratio is not None:
                    width = min(photo.width, round(photo.height * aspect_ratio))
                    height = round(width / aspect_ratio)
                    photo = ImageOps.fit(photo, (width, height))
                photo.thumbnail((1600, 1600))
                output = io.BytesIO()
                photo.save(output, format="JPEG", quality=85)  # no EXIF/GPS or input filename
    except (ValueError, binascii.Error, OSError, UnidentifiedImageError,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, "Use a valid JPEG/PNG photo, <=2 MB and <=16 megapixels") from None
    key = uuid.uuid4().hex + ".jpg"
    path = media_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(output.getvalue())
    return key


def delete_image(key: str):
    media_path(key).unlink(missing_ok=True)
