import base64
import io
from concurrent.futures import ThreadPoolExecutor

import pytest
from PIL import Image
from v2_support import CANTEEN_ID, GPS, blog_body, finish_photos, seed_canteen

from app.core.config import settings

SOCIAL = "/api/v1/social"
TOGETHER = "/api/v1/together"


@pytest.fixture
def people(client, headers, account, tmp_path, monkeypatch, session_factory):
    monkeypatch.setattr(settings, "media_directory", str(tmp_path / "photos"))
    seed_canteen(session_factory)
    result = [(headers, account["user"]["id"])]
    for index in range(1, 4):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": f"connection{index}",
                "password": "synthetic-connection-password",
                "display_name": f"Person {index}",
            },
        )
        assert response.status_code == 201
        data = response.json()
        result.append(({"Authorization": "Bearer " + data["access_token"]}, data["user"]["id"]))
    return result


@pytest.fixture
def photo():
    stream = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(stream, format="JPEG")
    return base64.b64encode(stream.getvalue()).decode()


def befriend(client, first, second):
    code = client.get(SOCIAL + "/friend-code", headers=second[0]).json()["code"]
    request = client.post(SOCIAL + "/friends", headers=first[0], json={"code": code})
    assert request.status_code == 201
    assert client.post(SOCIAL + f"/follows/{first[1]}", headers=second[0]).status_code == 200
    response = client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0])
    assert response.status_code == 200


def test_code_qr_acceptance_rotation_and_no_directory(client, people):
    first, second, outsider, _ = people
    for person in (first, second):
        assert (
            client.put(
                SOCIAL + "/privacy", headers=person[0], json={"is_private": True}
            ).status_code
            == 200
        )
    assert client.get(SOCIAL + "/friend-code").status_code == 401
    codes = [client.get(SOCIAL + "/friend-code", headers=p[0]).json()["code"] for p in people]
    assert len(set(codes)) == 4 and all(len(c) == 20 for c in codes)
    qr = client.get(SOCIAL + "/friend-code/image", headers=first[0])
    assert qr.headers["content-type"] == "image/png"
    assert qr.headers["cache-control"] == "no-store"
    with Image.open(io.BytesIO(qr.content)) as image:
        assert image.width == image.height and image.width >= 200
    assert (
        client.post(SOCIAL + "/friends", headers=first[0], json={"code": codes[0]}).status_code
        == 422
    )
    formatted = "-".join(codes[1][i : i + 4] for i in range(0, 20, 4)).lower()
    request = client.post(SOCIAL + "/friends", headers=first[0], json={"code": formatted})
    assert request.status_code == 201 and request.json()["friend_status"] == "outgoing"
    assert "email" not in request.json() and "code" not in request.json()
    # Crossed private follows stay pending until each recipient approves.
    crossed = client.post(SOCIAL + "/friends", headers=second[0], json={"code": codes[0]})
    assert crossed.json()["friend_status"] == "incoming"
    url = SOCIAL + f"/friends/{second[1]}/accept"
    assert client.post(url, headers=first[0]).status_code == 200
    assert (
        client.get(SOCIAL + f"/people/{second[1]}", headers=first[0]).json()["friend_status"]
        != "friends"
    )
    assert client.post(url, headers=outsider[0]).status_code == 404
    assert client.get(SOCIAL + "/connections?group=friends", headers=first[0]).json() == []
    accepted = client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0])
    assert accepted.json()["friend_status"] == "friends"
    assert client.post(SOCIAL + f"/friends/{first[1]}/accept", headers=second[0]).status_code == 200
    rotated = client.post(SOCIAL + "/friend-code/rotate", headers=second[0]).json()["code"]
    assert rotated != codes[1]
    assert (
        client.post(SOCIAL + "/friends", headers=outsider[0], json={"code": codes[1]}).status_code
        == 404
    )
    assert len(client.get(SOCIAL + "/connections?group=friends", headers=first[0]).json()) == 1
    # Code rotation doesn't revoke an accepted friendship.
    assert client.get(SOCIAL + "/connections?group=friends", headers=outsider[0]).json() == []


def test_decline_cancel_self_follow_and_forged_input(client, people):
    first, second, *_ = people
    code = client.get(SOCIAL + "/friend-code", headers=second[0]).json()["code"]
    assert (
        client.post(SOCIAL + "/friends", headers=first[0], json={"code": "Z" * 20}).status_code
        == 422
    )
    assert (
        client.post(
            SOCIAL + "/friends", headers=first[0], json={"code": code, "requester_id": second[1]}
        ).status_code
        == 422
    )
    for actor in (first, second):
        assert (
            client.post(SOCIAL + "/friends", headers=first[0], json={"code": code}).status_code
            == 201
        )
        assert (
            client.delete(
                SOCIAL + f"/friends/{(second if actor == first else first)[1]}", headers=actor[0]
            ).status_code
            == 204
        )
        assert client.get(SOCIAL + "/connections?group=outgoing", headers=first[0]).json() == []
    assert client.post(SOCIAL + f"/follows/{first[1]}", headers=first[0]).status_code == 422
    assert client.post(SOCIAL + "/follows/not-an-id", headers=first[0]).status_code == 422
    assert client.get(SOCIAL + "/connections?group=everyone", headers=first[0]).status_code == 422
    assert (
        client.get(SOCIAL + "/connections?group=friends&limit=500", headers=first[0]).status_code
        == 422
    )


def test_follow_audience_and_direct_image_authorization_matrix(client, people, photo):
    owner, friend, follower, stranger = people
    befriend(client, owner, friend)
    assert client.post(SOCIAL + f"/follows/{owner[1]}", headers=follower[0]).status_code == 200
    posts = {}
    for visibility in ("private", "friends", "public"):
        response = client.post(
            SOCIAL + "/posts",
            headers=owner[0],
            json={
                **blog_body(client, owner[0], photo),
                "image_base64": photo,
                "visibility": visibility,
                "caption": visibility,
            },
        )
        assert response.status_code == 201
        posts[visibility] = response.json()
    for viewer, readable in (
        (owner, {"private", "friends", "public"}),
        (friend, {"friends", "public"}),
        (follower, {"public"}),
        (stranger, {"public"}),
    ):
        for visibility, post in posts.items():
            path = "/api/v1" + post["image_path"]
            assert client.get(path).status_code == 401
            assert client.get(path, headers=viewer[0]).status_code == (
                200 if visibility in readable else 404
            )
        community = client.get(SOCIAL + "/posts?scope=community", headers=viewer[0]).json()
        assert [p["id"] for p in community] == [posts["public"]["id"]]
        assert "email" not in community[0] and community[0]["owner_id"] == owner[1]
    own = client.get(SOCIAL + "/posts", headers=owner[0]).json()
    assert len(own) == 3
    assert client.get(SOCIAL + "/posts", headers=follower[0]).json() == []
    assert len(client.get(SOCIAL + "/posts?scope=following", headers=follower[0]).json()) == 1
    assert client.get(SOCIAL + "/posts?scope=friends", headers=follower[0]).json() == []
    assert len(client.get(SOCIAL + "/posts?scope=friends", headers=friend[0]).json()) == 2
    assert [
        p["id"] for p in client.get(SOCIAL + "/posts?scope=following", headers=friend[0]).json()
    ] == [posts["public"]["id"]]
    url = SOCIAL + f"/posts/{posts['public']['id']}/audience"
    assert client.patch(url, headers=follower[0], json={"visibility": "friends"}).status_code == 404
    assert (
        client.patch(
            url, headers=owner[0], json={"visibility": "friends", "owner_id": follower[1]}
        ).status_code
        == 422
    )
    assert client.patch(url, headers=owner[0], json={"visibility": "friends"}).status_code == 200
    assert (
        client.get("/api/v1" + posts["public"]["image_path"], headers=follower[0]).status_code
        == 404
    )
    assert client.get(SOCIAL + "/posts?scope=following", headers=follower[0]).json() == []
    assert client.delete(SOCIAL + f"/friends/{owner[1]}", headers=friend[0]).status_code == 204
    assert (
        client.get("/api/v1" + posts["friends"]["image_path"], headers=friend[0]).status_code == 404
    )


def test_block_is_bidirectional_for_access_but_unblock_is_not_reconnect(client, people, photo):
    first, second, *_ = people
    befriend(client, first, second)
    for viewer, author in ((first, second), (second, first)):
        client.post(SOCIAL + f"/follows/{author[1]}", headers=viewer[0])
    post = client.post(
        SOCIAL + "/posts",
        headers=first[0],
        json=blog_body(client, first[0], photo, visibility="public"),
    ).json()
    assert client.post(SOCIAL + f"/blocks/{second[1]}", headers=first[0]).status_code == 204
    assert client.get("/api/v1" + post["image_path"], headers=second[0]).status_code == 404
    assert client.get(SOCIAL + "/posts?scope=community", headers=second[0]).json() == []
    for actor, target in ((first, second), (second, first)):
        assert client.get(SOCIAL + "/connections?group=friends", headers=actor[0]).json() == []
        assert client.get(SOCIAL + "/connections?group=following", headers=actor[0]).json() == []
        assert client.post(SOCIAL + f"/follows/{target[1]}", headers=actor[0]).status_code == 404
        code = client.get(SOCIAL + "/friend-code", headers=target[0]).json()["code"]
        assert (
            client.post(SOCIAL + "/friends", headers=actor[0], json={"code": code}).status_code
            == 404
        )
    assert len(client.get(SOCIAL + "/connections?group=blocked", headers=first[0]).json()) == 1
    # The blocked account cannot remove someone else's block.
    client.delete(SOCIAL + f"/blocks/{first[1]}", headers=second[0])
    assert client.get("/api/v1" + post["image_path"], headers=second[0]).status_code == 404
    assert client.delete(SOCIAL + f"/blocks/{second[1]}", headers=first[0]).status_code == 204
    assert client.get("/api/v1" + post["image_path"], headers=second[0]).status_code == 200
    assert client.get(SOCIAL + "/connections?group=friends", headers=first[0]).json() == []
    assert client.get(SOCIAL + "/connections?group=following", headers=first[0]).json() == []


def test_together_and_album_require_current_friendship_and_participation(client, people, photo):
    first, second, outsider, _ = people
    invitation = {"friend_id": second[1], "canteen_id": CANTEEN_ID}
    client.post(SOCIAL + f"/follows/{second[1]}", headers=first[0])
    assert client.post(TOGETHER + "/sessions", headers=first[0], json=invitation).status_code == 403
    befriend(client, first, second)
    befriend(client, first, outsider)
    result = client.post(TOGETHER + "/sessions", headers=first[0], json=invitation)
    assert result.status_code == 201 and result.json()["friendship_active"]
    url = TOGETHER + "/sessions/" + result.json()["id"]
    client.post(url + "/accept", headers=second[0])
    for actor in (first, second):
        assert (
            client.post(
                url + "/confirm", headers=actor[0], json={"method": "gps", "location": GPS}
            ).status_code
            == 200
        )
    completed = finish_photos(client, url, first[0], second[0], photo)
    memory = completed["photos"][0]
    path = "/api/v1" + memory["image_path"]
    assert client.get(path, headers=second[0]).status_code == 200
    assert client.get(path, headers=outsider[0]).status_code == 404
    client.delete(SOCIAL + f"/friends/{second[1]}", headers=first[0])
    for actor in (first, second):
        assert client.get(url + "/memories", headers=actor[0]).status_code == 403
        assert client.get(path, headers=actor[0]).status_code == 403
        assert (
            client.post(
                url + "/memories", headers=actor[0], json={"image_base64": photo}
            ).status_code
            == 403
        )
    history = client.get(TOGETHER + "/sessions", headers=first[0]).json()[0]
    assert history["status"] == "completed" and not history["friendship_active"]
    befriend(client, first, second)
    assert client.get(path, headers=second[0]).status_code == 200
    # Removing friendship midway blocks accept/confirm without deleting history.
    pending = client.post(TOGETHER + "/sessions", headers=first[0], json=invitation).json()
    pending_url = TOGETHER + "/sessions/" + pending["id"]
    client.post(SOCIAL + f"/blocks/{first[1]}", headers=second[0])
    assert client.post(pending_url + "/accept", headers=second[0]).status_code == 404
    assert (
        client.post(
            pending_url + "/confirm", headers=first[0], json={"method": "manual"}
        ).status_code
        == 404
    )
    assert client.post(pending_url + "/cancel", headers=first[0]).status_code == 404


def test_concurrent_requests_and_follows_create_one_relationship(client, people):
    first, second, *_ = people
    code = client.get(SOCIAL + "/friend-code", headers=second[0]).json()["code"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        requests = list(
            pool.map(
                lambda _: client.post(SOCIAL + "/friends", headers=first[0], json={"code": code}),
                range(4),
            )
        )
        follows = list(
            pool.map(
                lambda _: client.post(SOCIAL + f"/follows/{second[1]}", headers=first[0]), range(4)
            )
        )
    assert all(r.status_code == 201 for r in requests)
    assert all(r.status_code == 200 for r in follows)
    assert client.get(SOCIAL + "/connections?group=outgoing", headers=first[0]).json() == []
    assert client.get(SOCIAL + "/connections?group=friends", headers=first[0]).json() == []
    assert len(client.get(SOCIAL + "/connections?group=following", headers=first[0]).json()) == 1
