import base64
import json
import subprocess
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from app.modules.food.models import Canteen, Dish
from app.modules.vision import receipt
from app.modules.vision.router import receipt_limiter

URL = "/api/v1/vision/receipt"
GOOD = {
    "store": "Shuimu",
    "total_twd": 140,
    "items": [
        {"name": "雞腿便當", "name_en": "Chicken leg bento", "qty": 1, "price_twd": 95},
        {"name": "紅茶", "name_en": "Black tea", "qty": 2, "price_twd": 40},
        {"name": "神秘", "name_en": "Mystery", "qty": 1, "price_twd": 777},
    ],
}


def payload():
    buffer = BytesIO()
    image = Image.new("RGB", (40, 30), "white")
    image.getexif()[274] = 6
    image.save(buffer, "JPEG", exif=image.getexif())
    return {"image_base64": base64.b64encode(buffer.getvalue()).decode()}


@pytest.fixture(autouse=True)
def enabled(monkeypatch):
    monkeypatch.setenv("RECEIPT_ENABLED", "true")
    receipt_limiter.attempts.clear()


@pytest.fixture
def menu(session_factory):
    with session_factory() as db:
        db.add(Canteen(id=1, name="Shuimu · 水木餐廳", area="T", source="t"))
        db.add_all([
            Dish(id=1, canteen_id=1, name="[A] Chicken leg bento", price_twd=95, diet="omnivore",
                 source="t"),
            Dish(id=2, canteen_id=1, name="[A] Pork bento", price_twd=95, diet="omnivore",
                 source="t"),
            Dish(id=3, canteen_id=1, name="[B] Black tea", price_twd=20, diet="vegan", source="t"),
            Dish(id=4, canteen_id=1, name="[B] Black tea", price_twd=20, diet="vegan", source="t",
                 available=False),
        ])
        db.commit()


def agy(monkeypatch, data=None, **overrides):
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs, kwargs["cwd"]))
        out = {"status": "SUCCESS", "structured_output": GOOD if data is None else data}
        return SimpleNamespace(returncode=0, stdout=json.dumps(out), stderr="", **overrides)

    monkeypatch.setattr(receipt.subprocess, "run", run)
    return calls


def test_auth_required(client):
    assert client.post(URL, json=payload()).status_code == 401


def test_disabled_is_503(client, headers, monkeypatch):
    monkeypatch.setenv("RECEIPT_ENABLED", "false")
    response = client.post(URL, json=payload(), headers=headers)
    assert response.status_code == 503


@pytest.mark.parametrize("failure", ["exit", "timeout", "json", "status", "schema", "missing"])
def test_agy_failures_are_502(client, headers, monkeypatch, failure):
    def run(argv, **kwargs):
        if failure == "timeout":
            raise subprocess.TimeoutExpired(argv, 100)
        if failure == "missing":
            raise FileNotFoundError
        out = {
            "exit": "{}", "json": "not json",
            "status": json.dumps({"status": "ERROR", "structured_output": GOOD}),
            "schema": json.dumps({"status": "SUCCESS", "structured_output": {"items": "x"}}),
        }[failure]
        return SimpleNamespace(returncode=1 if failure == "exit" else 0, stdout=out)

    monkeypatch.setattr(receipt.subprocess, "run", run)
    assert client.post(URL, json=payload(), headers=headers).status_code == 502


def test_happy_path_and_matching(client, headers, menu, monkeypatch):
    agy(monkeypatch)
    body = client.post(URL, json=payload(), headers=headers).json()
    assert body["status"] == "ok" and body["provider"] == "agy" and body["total_twd"] == 140
    bento, tea, mystery = body["items"]
    assert [c["dish_id"] for c in bento["candidates"]] == [1, 2]
    assert bento["candidates"][0]["confidence"] > bento["candidates"][1]["confidence"]
    assert [c["dish_id"] for c in tea["candidates"]] == [3]  # qty 2 / 40 TWD, unavailable skipped
    assert mystery["candidates"] == []


def test_unreadable(client, headers, monkeypatch):
    agy(monkeypatch, {"store": None, "items": [], "total_twd": None})
    body = client.post(URL, json=payload(), headers=headers).json()
    assert body["status"] == "unreadable" and body["items"] == []


def test_argv_tempdir_and_exif(client, headers, monkeypatch):
    seen = {}

    def run(argv, **kwargs):
        seen.update(argv=argv, kwargs=kwargs)
        with Image.open(Path(kwargs["cwd"]) / "receipt.jpg") as saved:
            seen["exif"] = len(saved.getexif())
        return SimpleNamespace(returncode=0, stdout=json.dumps(
            {"status": "SUCCESS", "structured_output": GOOD}))

    monkeypatch.setattr(receipt.subprocess, "run", run)
    assert client.post(URL, json=payload(), headers=headers).status_code == 200
    assert "--sandbox" in seen["argv"] and not seen["kwargs"].get("shell")
    assert seen["exif"] == 0 and not Path(seen["kwargs"]["cwd"]).exists()


def test_rate_limit(client, headers, monkeypatch):
    agy(monkeypatch)
    codes = [client.post(URL, json=payload(), headers=headers).status_code for _ in range(7)]
    assert codes[:6] == [200] * 6 and codes[6] == 429


def test_null_optionals_default_and_bad_items_are_dropped(client, headers, menu, monkeypatch):
    agy(monkeypatch, {"store": None, "total_twd": None, "items": [
        {"name": "Black tea", "name_en": None, "qty": None, "price_twd": 20},
        {"name": None, "name_en": "x", "qty": 1, "price_twd": 20},
        {"name": "Free", "name_en": "y", "qty": 1, "price_twd": None},
    ]})
    body = client.post(URL, json=payload(), headers=headers).json()
    assert [(i["name"], i["qty"], i["name_en"]) for i in body["items"]] == [("Black tea", 1, "")]
