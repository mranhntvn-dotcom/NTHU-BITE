"""Profile banners accept originals up to 10 MB; every other upload keeps the 7 MB request bound."""

import asyncio
import base64
import io
import os
from collections import deque

import pytest
from PIL import Image

from app.core.body_limit import BodyLimitMiddleware
from app.core.config import settings
from app.core.image_policy import (
    BANNER_MAX_BYTES,
    BANNER_PATH,
    BANNER_REQUEST_BYTES,
    MAX_IMAGE_REQUEST_BYTES,
)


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


def test_banner_route_has_its_own_larger_request_budget():
    assert BANNER_REQUEST_BYTES > 4 * BANNER_MAX_BYTES // 3
    reached, _ = run_middleware(BANNER_PATH, MAX_IMAGE_REQUEST_BYTES + 2_000_000)
    assert reached
    reached, responses = run_middleware(BANNER_PATH, BANNER_REQUEST_BYTES + 1)
    assert not reached and responses[0]["status"] == 413
    reached, responses = run_middleware("/api/v1/auth/avatar", MAX_IMAGE_REQUEST_BYTES + 1)
    assert not reached and responses[0]["status"] == 413


def put_banner(client, headers, raw):
    revision = client.get("/api/v1/club/banner", headers=headers).json()["revision"]
    return client.put("/api/v1/club/banner", headers=headers,
                      json={"data_base64": base64.b64encode(raw).decode(), "revision": revision})


def test_eight_mb_photo_banner_is_accepted(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    data = io.BytesIO()
    # Incompressible noise keeps the PNG above the old 5 MB limit.
    noise = Image.frombytes("RGB", (1700, 1700), os.urandom(1700 * 1700 * 3))
    noise.save(data, "PNG", compress_level=0)
    raw = data.getvalue()
    assert 5_000_000 < len(raw) <= BANNER_MAX_BYTES
    response = put_banner(client, headers, raw)
    assert response.status_code == 200, response.text
    assert response.json()["kind"] == "image"


def test_banner_over_ten_mb_is_rejected(client, headers, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "media"))
    response = put_banner(client, headers, b"\x89PNG\r\n\x1a\n" + b"\0" * BANNER_MAX_BYTES)
    # Rejected by request bound, schema length or the decoded-size check; never stored.
    assert response.status_code in (413, 422)
    assert client.get("/api/v1/club/banner", headers=headers).json()["kind"] == "none"


@pytest.mark.parametrize("path", ["/api/v1/club/banner/", "/api/v1/club/bannerx"])
def test_only_the_exact_banner_path_is_widened(path):
    reached, responses = run_middleware(path, MAX_IMAGE_REQUEST_BYTES + 1)
    assert not reached and responses[0]["status"] == 413
