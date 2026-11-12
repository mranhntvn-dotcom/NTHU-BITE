"""Retired banners use the shared bounded request budget."""

import asyncio
from collections import deque

import pytest

from app.core.body_limit import BodyLimitMiddleware
from app.core.image_policy import MAX_IMAGE_REQUEST_BYTES


def run_middleware(path, total_bytes):
    chunks = deque()
    remaining = total_bytes
    while remaining > 0:
        size = min(1_000_000, remaining)
        remaining -= size
        chunks.append({"type": "http.request", "body": b"x" * size, "more_body": remaining > 0})
    reached, responses = [], []

    async def downstream(scope, receive, send):
        reached.append((await receive())["body"])

    async def receive():
        return chunks.popleft()

    async def send(message):
        responses.append(message)

    scope = {"type": "http", "method": "PUT", "path": path}
    asyncio.run(BodyLimitMiddleware(downstream)(scope, receive, send))
    return bool(reached), responses


@pytest.mark.parametrize("path", [
    "/api/v1/club/banner", "/api/v1/club/banner/", "/api/v1/auth/avatar",
])
def test_no_banner_request_budget_exception(path):
    reached, _ = run_middleware(path, MAX_IMAGE_REQUEST_BYTES)
    assert reached
    reached, responses = run_middleware(path, MAX_IMAGE_REQUEST_BYTES + 1)
    assert not reached and responses[0]["status"] == 413
