"""Integration boundaries: activity credit and canonical party membership."""

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.modules.food.models import Canteen
from app.modules.social.models import Post
from app.modules.together.community_models import GroupInvitation


def register(client, name):
    result = client.post(
        "/api/v1/auth/register", json={"username": name, "password": "synthetic-password-123"}
    ).json()
    return result["user"]["id"], {"Authorization": "Bearer " + result["access_token"]}


def table(client, headers, session_factory):
    with session_factory() as db:
        db.add(
            Canteen(id=1, name="[DEMO] Test hall", area="Campus", source="fixture", is_demo=True)
        )
        db.commit()
    payload = {
        "title": "Lunch club",
        "canteen_id": 1,
        "scheduled_at": int(time.time()) + 60,
        "capacity": 2,
        "client_key": "integration-party-001",
    }
    result = client.post("/api/v1/together/parties", headers=headers, json=payload)
    assert result.status_code == 201, result.text
    return result.json(), payload


def test_retry_key_does_not_silently_discard_changed_party(client, headers, session_factory):
    row, payload = table(client, headers, session_factory)
    changed = client.post(
        "/api/v1/together/parties", headers=headers, json={**payload, "title": "Different lunch"}
    )
    assert changed.status_code == 409
    assert (
        client.post("/api/v1/together/parties", headers=headers, json=payload).json()["id"]
        == row["id"]
    )


def test_two_simultaneous_guests_cannot_take_one_seat(client, headers, session_factory):
    row, _ = table(client, headers, session_factory)
    _, a = register(client, "concurrenta")
    _, b = register(client, "concurrentb")

    def join(auth):
        with TestClient(client.app) as peer:
            return peer.post(
                "/api/v1/together/parties/" + row["id"] + "/join", headers=auth
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(join, (a, b))) == [200, 409]
    listed = client.get("/api/v1/together/parties", headers=headers).json()["items"]
    assert listed[0]["member_count"] == 2


def test_party_invitation_cannot_bypass_capacity_or_host_rules(
    client, headers, session_factory, account
):
    from app.modules.social.models import Follow

    row, _ = table(client, headers, session_factory)
    guest_id, guest = register(client, "inviteguest")
    outsider_id, outsider = register(client, "inviteother")
    host = account["user"]["id"]
    with session_factory() as db:
        for owner, target in ((host, outsider_id), (outsider_id, host)):
            db.add(Follow(owner_id=owner, target_id=target, status="active"))
        db.commit()
    chat = row["conversation_id"]
    invite = client.post(
        "/api/v1/together/groups/" + chat + "/invitations",
        headers=headers,
        json={"user_id": outsider_id},
    )
    assert invite.status_code == 409
    client.post("/api/v1/together/parties/" + row["id"] + "/join", headers=guest)
    with session_factory() as db:
        db.add(
            GroupInvitation(
                conversation_id=chat,
                user_id=outsider_id,
                inviter_id=host,
                status="pending",
                created_at=int(time.time()),
                expires_at=int(time.time()) + 300,
            )
        )
        db.commit()
    assert (
        client.post(
            "/api/v1/together/groups/" + chat + "/invitations/accept", headers=outsider
        ).status_code
        == 409
    )
    assert (
        client.post("/api/v1/together/groups/" + chat + "/leave", headers=headers).status_code
        == 409
    )
    assert (
        client.post(
            "/api/v1/together/groups/" + chat + "/role",
            headers=headers,
            json={"user_id": guest_id, "role": "owner"},
        ).status_code
        == 409
    )
    assert client.get("/api/v1/together/conversations/" + chat, headers=guest).status_code == 200


def test_post_credit_uses_progression_and_survives_source_deletion(
    client, headers, account, session_factory, monkeypatch
):
    from app.modules.club import service

    stamp = int(datetime(2026, 11, 8, 15, 59, tzinfo=UTC).timestamp())
    monkeypatch.setattr(service, "now_seconds", lambda: stamp + 120)
    with session_factory() as db:
        for n, created in enumerate((stamp, stamp + 1, stamp + 120)):
            db.add(
                Post(
                    id=f"synthetic-photo-{n}",
                    owner_id=account["user"]["id"],
                    caption="[DEMO] meal",
                    media_key=f"fixture-{n}",
                    created_at=created,
                    visibility="private",
                    purpose="blog",
                )
            )
        db.add(
            Post(
                id="synthetic-text",
                owner_id=account["user"]["id"],
                caption="[DEMO] question",
                media_key="",
                created_at=stamp + 120,
                visibility="private",
                purpose="question",
            )
        )
        db.commit()
    result = client.get("/api/v1/club/stats", headers=headers).json()
    from app.modules.progression.models import Ledger
    from app.modules.progression.rules import level_for_xp, xp_to_level
    progress = client.get("/api/v1/progress/me", headers=headers).json()
    assert result["cp"] == progress["xp"]
    assert result["level"] == level_for_xp(progress["xp"])
    assert result["next_level_cp"] == xp_to_level(result["level"] + 1)
    with session_factory() as db:
        # Photos without a matching same-day meal have no bonus; posts cap at 2/day.
        rows = list(db.scalars(select(Ledger).where(Ledger.kind == "post")))
        assert len(rows) == 4 and sum(r.xp for r in rows) == 20
        assert not list(db.scalars(select(Ledger).where(Ledger.kind == "photo")))
    client.put("/api/v1/club/preferences", headers=headers, json={"leaderboard_opt_in": True})
    assert (
        client.get("/api/v1/club/leaderboard", headers=headers).json()["items"][0]["cp"]
        == progress["xp"]
    )
    with session_factory() as db:
        db.delete(db.scalar(select(Post).where(Post.id == "synthetic-photo-2")))
        db.commit()
    assert client.get("/api/v1/club/stats", headers=headers).json()["cp"] == progress["xp"]


def test_host_block_cancels_party_before_automatic_departure(
    client, headers, account, session_factory
):
    from app.modules.together.interface import end_pair
    from app.modules.together.party_models import Party

    row, _ = table(client, headers, session_factory)
    guest_id, guest = register(client, "departguest")
    assert (
        client.post("/api/v1/together/parties/" + row["id"] + "/join", headers=guest).status_code
        == 200
    )
    with session_factory() as db:
        end_pair(db, account["user"]["id"], guest_id)
        db.commit()
        assert db.get(Party, row["id"]).status == "cancelled"
    assert client.get("/api/v1/together/parties", headers=guest).json()["items"] == []
