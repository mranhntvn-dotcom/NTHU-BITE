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
from app.core.media import media_path
from app.modules.together.policy import HOUR, decide_credit, taiwan_day, taiwan_month


@pytest.mark.parametrize("key", ["../private.jpg", "a.jpg", "a" * 32 + ".png", "/etc/passwd"])
def test_media_keys_reject_traversal_and_non_generated_names(key):
    with pytest.raises(HTTPException) as error:
        media_path(key)
    assert error.value.status_code == 404


def test_chunked_request_cannot_exceed_limit_before_json_parsing():
    messages = deque(
        [{"type": "http.request", "body": b"x" * 1_000_000, "more_body": True} for _ in range(4)]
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
    encoded = base64.b64encode(b"x" * 2_000_001).decode()
    result = client.post(
        "/api/v1/social/posts", headers=headers, json=blog_body(client, headers, encoded)
    )
    assert result.status_code == 422
