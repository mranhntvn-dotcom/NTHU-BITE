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
from app.core.image_policy import MAX_IMAGE_BYTES


def media_path(key: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32}\.jpg", key):
        raise HTTPException(404, "Photo unavailable")
    return Path(settings.media_directory).resolve() / key


def save_image(encoded: str, *, aspect_ratio: float | None = None,
               max_input_bytes: int = MAX_IMAGE_BYTES) -> str:
    try:
        raw = base64.b64decode(encoded, validate=True)
        if not raw or len(raw) > max_input_bytes:
            raise ValueError("Photo is too large")
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as source:
                if source.format not in {"JPEG", "PNG"}:
                    raise ValueError("Use a JPEG or PNG photo")
                source.verify()
            with Image.open(io.BytesIO(raw)) as source:
                photo = ImageOps.exif_transpose(source).convert("RGB")
                if aspect_ratio is not None:
                    width = min(photo.width, round(photo.height * aspect_ratio))
                    height = round(width / aspect_ratio)
                    photo = ImageOps.fit(photo, (width, height))
                # Keep the original/cropped resolution when it fits. A fixed
                # thumbnail ceiling would defeat high-resolution uploads.
                while True:
                    for quality in (95, 92, 88, 84):
                        output = io.BytesIO()
                        photo.save(output, format="JPEG", quality=quality, optimize=True)
                        if output.tell() <= MAX_IMAGE_BYTES:
                            break
                    if output.tell() <= MAX_IMAGE_BYTES:
                        break
                    ratio = (MAX_IMAGE_BYTES / output.tell()) ** 0.5 * 0.95
                    photo = photo.resize(
                        (max(1, int(photo.width * ratio)), max(1, int(photo.height * ratio))),
                        Image.Resampling.LANCZOS,
                    )
    except (ValueError, binascii.Error, OSError, UnidentifiedImageError,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, "Use a valid JPEG/PNG photo up to 5 MB") from None
    key = uuid.uuid4().hex + ".jpg"
    path = media_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(output.getvalue())
    return key


def delete_image(key: str):
    media_path(key).unlink(missing_ok=True)
