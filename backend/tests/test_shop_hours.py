from datetime import datetime

import pytest

from app.modules.food.hours import TAIPEI, parse_day, shop_info, status, validate

INFO = {"floor": "2F", "hours": {"mon": "11:00-14:00,17:00-20:00", "sat": "closed"},
        "closed_dates": [{"date": "2026-11-16", "part": "dinner"}], "hours_note": "Note"}


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=TAIPEI)


def test_parse_and_validate():
    assert parse_day("11:00-14:00, 17:00-20:00") == [(660, 840), (1020, 1200)]
    assert parse_day("closed") == [] and parse_day("00:00-24:00") == [(0, 1440)]
    for bad in ("11-14", "14:00-11:00", "25:00-26:00"):
        with pytest.raises(ValueError):
            parse_day(bad)
    validate(INFO)
    for bad in ({"floor": "second"}, {"hours": {"funday": "closed"}},
                {"closed_dates": [{"date": "2026-11-16", "part": "brunch"}]}):
        with pytest.raises(ValueError):
            validate(bad)


def test_status_open_closed_partial_and_unknown():
    assert status(INFO, at("2026-11-09 12:00"))["open_now"] is True  # Monday lunch
    assert status(INFO, at("2026-11-09 15:00"))["open_now"] is False  # between services
    assert status(INFO, at("2026-11-14 12:00"))["today_hours"] == "Closed today"  # Saturday
    monday_off = status(INFO, at("2026-11-16 18:00"))  # dinner cancelled that Monday
    assert monday_off["today_hours"] == "11:00-14:00" and monday_off["open_now"] is False
    assert status(INFO, at("2026-11-10 12:00"))["open_now"] is None  # Tuesday not listed
    assert status(INFO, at("2026-11-09 12:00"))["floor"] == "2F"


def test_real_venue_file_is_valid_and_served(client, headers, session_factory):
    assert shop_info(3101)["floor"] == "2F" and shop_info(3113)["floor"] == "3F"
    from app.modules.food.models import Canteen, Shop
    with session_factory() as db:
        db.add(Canteen(id=1003, name="Fengyun", area="Campus", description="", source="test"))
        db.flush()
        db.add(Shop(id=3101, canteen_id=1003, name="You Ji", source="test", is_demo=False))
        db.commit()
    shop = client.get("/api/v1/food/shops", headers=headers, params={"canteen_id": 1003}).json()[0]
    assert shop["floor"] == "2F" and shop["today_hours"] and shop["open_now"] in (True, False)
