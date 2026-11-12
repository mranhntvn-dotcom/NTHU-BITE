"""Library photo uploads for posts (DECISIONS 2026-11-12): allowed, labeled, never meal proof."""

import base64
import io

from PIL import Image
from test_connections import SOCIAL, people  # noqa: F401  (pytest fixture)


def jpeg(size=(40, 50)):
    stream = io.BytesIO()
    Image.new("RGB", size, "orange").save(stream, format="JPEG")
    return base64.b64encode(stream.getvalue()).decode()


def test_upload_posts_without_a_camera_ticket(client, people):  # noqa: F811
    me = people[0]
    body = {
        "purpose": "blog",
        "caption": "Lunch",
        "image_base64": jpeg(),
        "photo_source": "upload",
        "visibility": "public",
    }
    r = client.post(SOCIAL + "/posts", headers=me[0], json=body)
    assert r.status_code == 201, r.text
    post = r.json()
    assert post["photo_source"] == "upload" and post["image_path"]
    assert client.get(SOCIAL + f"/posts/{post['id']}/image", headers=me[0]).status_code == 200


def test_upload_rules(client, people):  # noqa: F811
    me = people[0]
    base = {"purpose": "blog", "caption": "Lunch"}
    # A camera photo still needs its ticket; an upload must not carry one.
    assert (
        client.post(
            SOCIAL + "/posts", headers=me[0], json={**base, "image_base64": jpeg()}
        ).status_code
        == 422
    )
    assert (
        client.post(
            SOCIAL + "/posts",
            headers=me[0],
            json={
                **base,
                "image_base64": jpeg(),
                "photo_source": "upload",
                "capture_ticket": "00000000-0000-0000-0000-000000000000",
            },
        ).status_code
        == 422
    )
    assert (
        client.post(
            SOCIAL + "/posts", headers=me[0], json={**base, "photo_source": "upload"}
        ).status_code
        == 422
    )
    text_only = client.post(
        SOCIAL + "/posts", headers=me[0], json={"purpose": "question", "caption": "Where?"}
    ).json()
    assert text_only["photo_source"] is None


def test_uploaded_photo_is_not_meal_proof(client, people, session_factory):  # noqa: F811
    from app.modules.progression.evidence import source_events

    me = people[0]
    body = {"purpose": "blog", "caption": "Lunch", "image_base64": jpeg(), "photo_source": "upload"}
    assert client.post(SOCIAL + "/posts", headers=me[0], json=body).status_code == 201
    with session_factory() as db:
        events = source_events(db, me[1], 2**40)
    assert [e.kind for e in events] == ["post"]
