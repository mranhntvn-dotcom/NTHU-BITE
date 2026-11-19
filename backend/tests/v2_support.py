"""Synthetic fixtures and real API steps shared by V2 regression tests."""

import base64
import io

from PIL import Image

from app.modules.food.models import Canteen, CanteenLocation

CANTEEN_ID = 900001
GPS = {"latitude": 24.8, "longitude": 120.9, "accuracy": 10}


def seed_canteen(factory):
    with factory() as db:
        db.add(
            Canteen(
                id=CANTEEN_ID,
                name="[DEMO] Test canteen",
                area="Synthetic",
                source="synthetic test fixture",
                description="",
                is_demo=True,
            )
        )
        db.flush()
        db.add(
            CanteenLocation(
                canteen_id=CANTEEN_ID,
                latitude=GPS["latitude"],
                longitude=GPS["longitude"],
                radius_m=100,
                source="synthetic test fixture",
            )
        )
        db.commit()


def sample_photo():
    stream = io.BytesIO()
    Image.new("RGB", (40, 40), "orange").save(stream, "JPEG")
    return base64.b64encode(stream.getvalue()).decode()


def blog_body(client, auth, image, **fields):
    ticket = client.post("/api/v1/capture/tickets", headers=auth, json={"purpose": "blog"})
    assert ticket.status_code == 201, ticket.text
    return {
        "purpose": "blog",
        "caption": "Meal",
        "image_base64": image,
        "capture_ticket": ticket.json()["id"],
        **fields,
    }


def finish_photos(client, path, first, second, image=None):
    image = image or sample_photo()
    for auth in (first, second):
        ticket = client.post(
            "/api/v1/capture/tickets",
            headers=auth,
            json={"purpose": "together", "session_id": path.rsplit("/", 1)[1]},
        )
        assert ticket.status_code == 201, ticket.text
        response = client.post(
            path + "/photos",
            headers=auth,
            json={"capture_ticket": ticket.json()["id"], "image_base64": image},
        )
        assert response.status_code == 200, response.text
    return response.json()
