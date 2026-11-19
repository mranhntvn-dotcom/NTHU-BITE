import asyncio
import base64
import io
from collections import deque
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from PIL import Image
from v2_support import blog_body

from app.core.body_limit import BodyLimitMiddleware
from app.core.image_policy import MAX_IMAGE_BYTES, MAX_IMAGE_REQUEST_BYTES
from app.core.media import media_path, save_image
from app.modules.together.policy import HOUR, decide_credit, taiwan_day, taiwan_month


@pytest.mark.parametrize("key", ["../private.jpg", "a.jpg", "a" * 32 + ".png", "/etc/passwd"])
def test_media_keys_reject_traversal_and_non_generated_names(key):
    with pytest.raises(HTTPException) as error:
        media_path(key)
    assert error.value.status_code == 404


def test_chunked_request_cannot_exceed_limit_before_json_parsing():
    messages = deque(
        [{"type": "http.request", "body": b"x" * 1_000_000, "more_body": True}
         for _ in range(MAX_IMAGE_REQUEST_BYTES // 1_000_000 + 1)]
    )
    responses = []

    async def downstream(*_):
        pytest.fail("Oversized request reached the application")

    async def receive():
        return messages.popleft()

    async def send(message):
        responses.append(message)

    asyncio.run(
        BodyLimitMiddleware(downstream)(
            {"type": "http", "method": "POST"},
            receive,
            send,
        )
    )
    assert responses[0]["status"] == 413


def test_unsupported_image_format_is_rejected(client, headers):
    image = Image.new("RGB", (20, 20), "green")
    stream = io.BytesIO()
    image.save(stream, format="GIF")
    result = client.post(
        "/api/v1/social/posts",
        headers=headers,
        json=blog_body(client, headers, base64.b64encode(stream.getvalue()).decode()),
    )
    assert result.status_code == 422


def test_exact_taiwan_day_and_month_boundary():
    before = int(datetime(2026, 10, 31, 15, 59, 59, tzinfo=UTC).timestamp())
    after = before + 1
    assert str(taiwan_day(before)) == "2026-10-31"
    assert str(taiwan_day(after)) == "2026-11-01"
    assert taiwan_month(before) != taiwan_month(after)
    events = [SimpleNamespace(credited_at=before - i * 3 * HOUR, recovery=True) for i in range(3)]
    assert not decide_credit(3, before - 3 * HOUR, events, before).credited
    assert decide_credit(3, before - 3 * HOUR, events, after).credited
    assert decide_credit(5, before - 73 * HOUR, events, after, True).recovered


def test_oversized_reference_ids_are_validation_errors(client, headers):
    huge = 2**63
    assert (
        client.get("/api/v1/food/dishes", headers=headers, params={"canteen_id": huge}).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/food/planner", headers=headers, json={"budget_twd": 100, "canteen_id": huge}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/social/posts",
            headers=headers,
            json=blog_body(client, headers, "AAAA", dish_id=huge),
        ).status_code
        == 422
    )


def test_raw_upload_size_limit(client, headers):
    encoded = base64.b64encode(b"x" * (MAX_IMAGE_BYTES + 1)).decode()
    result = client.post(
        "/api/v1/social/posts", headers=headers, json=blog_body(client, headers, encoded)
    )
    assert result.status_code == 422


def test_five_mb_boundary_and_high_resolution_are_preserved(client, headers, tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    original = io.BytesIO()
    exif = Image.Exif()
    exif[270] = "private source metadata"
    Image.new("RGB", (4500, 4000), "green").save(original, format="JPEG", exif=exif)
    # A valid 18 MP JPEG with padding exercises the exact decoded byte ceiling
    # and a >6 MB JSON request, not just the standalone image helper.
    raw = original.getvalue().ljust(MAX_IMAGE_BYTES, b"\0")
    result = client.post("/api/v1/auth/me/avatar", headers=headers,
                         json={"image_base64": base64.b64encode(raw).decode()})
    assert result.status_code == 200, result.text
    stored = client.get("/api/v1" + result.json()["avatar_path"], headers=headers)
    assert stored.status_code == 200
    assert len(stored.content) <= MAX_IMAGE_BYTES
    with Image.open(io.BytesIO(stored.content)) as photo:
        assert photo.size == (4500, 4000)
        assert not photo.getexif()
    too_large = client.post("/api/v1/auth/me/avatar", headers=headers,
                            json={"image_base64": base64.b64encode(raw + b"x").decode()})
    assert too_large.status_code == 422
    assert client.get("/api/v1" + result.json()["avatar_path"], headers=headers).status_code == 200


def test_large_image_storage_remains_bounded(tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "media_directory", str(tmp_path))
    image = Image.effect_noise((2800, 2600), 80).convert("RGB")
    original = io.BytesIO()
    image.save(original, format="JPEG", quality=70)
    assert len(original.getvalue()) <= MAX_IMAGE_BYTES
    key = save_image(base64.b64encode(original.getvalue()).decode())
    assert media_path(key).stat().st_size <= MAX_IMAGE_BYTES
    with Image.open(media_path(key)) as stored:
        assert stored.size == image.size
