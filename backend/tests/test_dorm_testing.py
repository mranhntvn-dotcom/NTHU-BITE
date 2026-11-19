# Imported pytest fixture intentionally shares the integration setup.
# ruff: noqa: F811
import time

from test_social_together_v2 import API, meal, ticket, world  # noqa: F401

from app.core.config import settings
from app.modules.food.venues import VenueConfig, configure


def test_dorm_mode_needs_both_confirmations_and_camera_photos(client, world, monkeypatch):
    monkeypatch.setattr(settings, "together_gps_enabled", False)
    people, _, image = world
    path = meal(client, world)
    assert client.get(path, headers=people[0]).json()["confirmation_mode"] == "test"
    assert (
        client.post(path + "/confirm", headers=people[0], json={"method": "manual"}).status_code
        == 422
    )
    first = client.post(path + "/confirm", headers=people[0], json={"method": "test"})
    assert first.status_code == 200
    assert first.json()["venue_locked"] and not first.json()["gps_ready"]
    assert (
        client.post(
            API + "/capture/tickets",
            headers=people[0],
            json={"purpose": "together", "session_id": path.rsplit("/", 1)[-1]},
        ).status_code
        == 409
    )
    both = client.post(path + "/confirm", headers=people[1], json={"method": "test"})
    assert both.json()["gps_ready"]
    for i, auth in enumerate(people[:2]):
        capture = ticket(client, auth, "together", path.rsplit("/", 1)[-1])
        result = client.post(
            path + "/photos", headers=auth, json={"capture_ticket": capture, "image_base64": image}
        )
        assert result.status_code == 200, result.text
        assert result.json()["status"] == ("accepted" if i == 0 else "completed")
    assert result.json()["verification"] == "test" and result.json()["credited"]
    # A completed test meal keeps its honest provenance after GPS is enabled.
    monkeypatch.setattr(settings, "together_gps_enabled", True)
    assert client.get(path, headers=people[0]).json()["verification"] == "test"


def test_dorm_flag_cannot_bypass_existing_gps_meal(client, world, monkeypatch):
    path = meal(client, world)
    monkeypatch.setattr(settings, "together_gps_enabled", False)
    assert (
        client.post(path + "/confirm", headers=world[0][0], json={"method": "test"}).status_code
        == 422
    )


def test_test_meal_cannot_continue_after_flag_disabled(client, world, monkeypatch):
    monkeypatch.setattr(settings, "together_gps_enabled", False)
    path = meal(client, world)
    monkeypatch.setattr(settings, "together_gps_enabled", True)
    assert (
        client.post(path + "/confirm", headers=world[0][0], json={"method": "test"}).status_code
        == 409
    )


def test_dorm_receipts_expire_and_require_both_recent_confirmations(client, world, monkeypatch):
    monkeypatch.setattr(settings, "together_gps_enabled", False)
    path = meal(client, world)
    start = int(time.time())
    monkeypatch.setattr("app.modules.together.router.time.time", lambda: start)
    client.post(path + "/confirm", headers=world[0][0], json={"method": "test"})
    monkeypatch.setattr("app.modules.together.router.time.time", lambda: start + 121)
    result = client.post(path + "/confirm", headers=world[0][1], json={"method": "test"})
    assert not result.json()["gps_ready"]
    result = client.post(path + "/confirm", headers=world[0][0], json={"method": "test"})
    assert result.json()["gps_ready"]


def test_sourced_campus_venues_are_repeatable_and_preserve_catalog(session_factory):
    import json
    from pathlib import Path

    import pytest

    from app.modules.food.models import Canteen, CanteenLocation

    data = VenueConfig.model_validate(
        json.loads(
            (Path(__file__).resolve().parents[2] / "docs/data/nthu-venues.json").read_text("utf-8")
        )
    )
    with session_factory() as db:
        configure(db, data)
        db.commit()
        configure(db, data)
        db.commit()
        assert db.get(CanteenLocation, 1001).latitude == 24.7931395
        assert db.get(Canteen, 1002).name.startswith("Shuimu")
        data.canteens[0]["name"] = "Conflicting catalog row"
        with pytest.raises(ValueError, match="different catalog"):
            configure(db, data)
        db.rollback()
        assert db.get(Canteen, 1001).name.startswith("Xiao Chi Bu")
