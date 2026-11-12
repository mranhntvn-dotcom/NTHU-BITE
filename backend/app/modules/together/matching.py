"""Historical matching profiles, catalog and private photos; dating writes are retired."""

import time
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.core.database import get_db
from app.core.media import media_path
from app.core.security import current_user
from app.modules.auth.interface import account_by_id, account_name
from app.modules.food.interface import matching_catalog
from app.modules.social.interface import are_friends, blocked, pair_key
from app.modules.together.community_models import (
    Conversation,
    MatchConnection,
    MatchingProfile,
    MatchQueue,
    MatchSlot,
)
from app.modules.together.community_schemas import (
    MatchingCatalogResponse,
    MatchingProfileResponse,
    QueueResponse,
)
from app.modules.together.policy import TAIPEI

router = APIRouter(prefix="/together", tags=["matching"])
WEIGHTS = {"dish_ids": 5.0, "shop_ids": 4.0, "tags": 1.5, "canteen_ids": 1.0}
QUEUE_SECONDS = 1800


def lock(db):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")


def age_of(profile):
    if profile.birth_date:
        born, today = date.fromisoformat(profile.birth_date), datetime.now(TAIPEI).date()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
    return profile.age


def mutual_filters(a, b):
    return (
        a.min_age <= age_of(b) <= a.max_age
        and b.min_age <= age_of(a) <= b.max_age
        and a.preferred_gender in ("any", b.gender)
        and b.preferred_gender in ("any", a.gender)
    )


def similarity(a, b):
    # Weighted Jaccard per level; increasing selections adds union, never raw points.
    # Broad canteen overlap is discounted when specific overlap already explains it.
    total, weight = 0.0, 0.0
    specific = False
    for key, scale in WEIGHTS.items():
        first, second = set(a.get(key, [])), set(b.get(key, []))
        if not first and not second:
            continue
        overlap = len(first & second) / len(first | second)
        if key in ("dish_ids", "shop_ids") and overlap:
            specific = True
        if key in ("tags", "canteen_ids") and specific:
            scale *= 0.25
        total += scale * overlap
        weight += scale
    return total / weight if weight else 0.0


def ranked_preferences(preferences, catalog):
    """Use canonical dish taxonomy as supplementary signal, without inventing shop links."""
    result = {key: list(value) for key, value in preferences.items()}
    selected = set(preferences.get("dish_ids", []))
    inferred_tags = {
        tag for dish in catalog["dishes"] if dish["id"] in selected for tag in dish["tags"]
    }
    result["tags"] = sorted(set(preferences.get("tags", [])) | inferred_tags)
    return result


def common_preferences(db, a, b):
    catalog = matching_catalog(db)
    result = []
    for key, collection in (
        ("dish_ids", "dishes"),
        ("shop_ids", "shops"),
        ("canteen_ids", "canteens"),
    ):
        shared = set(a.get(key, [])) & set(b.get(key, []))
        result.extend(
            "You both like " + r["name"] for r in catalog[collection] if r["id"] in shared
        )
    result.extend(
        "You both like " + tag for tag in sorted(set(a.get("tags", [])) & set(b.get("tags", [])))
    )
    return result[:6]


def eligible(db, first, second):
    return (
        first != second
        and account_by_id(db, first) is not None
        and account_by_id(db, second) is not None
        and not blocked(db, first, second)
        and not are_friends(db, first, second)
        and db.get(MatchSlot, first) is None
        and db.get(MatchSlot, second) is None
    )


def card(db, user_id):
    row = db.get(MatchingProfile, user_id)
    if row is None:
        return None
    return {
        "user_id": user_id,
        "display_name": account_name(db, user_id),
        "age": age_of(row),
        "bio": row.bio,
        "preferences": row.preferences,
        "photo_path": f"/together/matching/photos/{user_id}/image" if row.photo_key else None,
    }


@router.get("/matching/catalog", response_model=MatchingCatalogResponse)
def catalog(db=Depends(get_db), user=Depends(current_user)):
    values = matching_catalog(db)
    values["tags"] = sorted({tag for dish in values["dishes"] for tag in dish["tags"]})
    return values


@router.get("/matching/profile", response_model=MatchingProfileResponse | None)
def own_profile(db=Depends(get_db), user=Depends(current_user)):
    row = db.get(MatchingProfile, user.id)
    if row is None:
        return None
    return {
        **card(db, user.id),
        "gender": row.gender,
        "preferred_gender": row.preferred_gender,
        "min_age": row.min_age,
        "max_age": row.max_age,
        "birth_date": row.birth_date,
    }


@router.put("/matching/profile", response_model=MatchingProfileResponse)
def save_profile(user=Depends(current_user)):
    raise HTTPException(410, "Dating has been removed.")


def queue_state(db, user_id):
    slot = db.get(MatchSlot, user_id)
    if slot:
        row = db.get(MatchConnection, slot.connection_id)
        return {
            "status": "matched",
            "conversation_id": row.conversation_id,
            "connection_id": row.id,
            "common": row.common,
        }
    row = db.get(MatchQueue, user_id)
    now = int(time.time())
    return {
        "status": "searching" if row and row.expires_at > now else "expired" if row else "idle",
        "expires_at": row.expires_at if row else None,
    }


@router.get("/matching/queue", response_model=QueueResponse)
def queue_status(db=Depends(get_db), user=Depends(current_user)):
    return queue_state(db, user.id)


@router.delete("/matching/queue", response_model=QueueResponse)
def cancel_queue(user=Depends(current_user)):
    raise HTTPException(410, "Dating has been removed.")


@router.post("/matching/queue", response_model=QueueResponse)
def join_queue(user=Depends(current_user)):
    raise HTTPException(410, "Dating has been removed.")


@router.get("/matching/photos/{identifier}/image")
def matching_photo(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    from fastapi import Response

    from app.modules.together.interface import can_message

    row = db.get(MatchingProfile, identifier)
    from app.modules.together.swiping import candidate_photo_allowed, pair_record

    allowed = identifier == user.id
    pair = pair_record(db, user.id, identifier) if not allowed else None
    if pair and pair.ended_at is not None:
        raise HTTPException(404, "Photo unavailable")
    if not allowed:
        allowed = candidate_photo_allowed(db, user.id, identifier)
    if not allowed and not blocked(db, user.id, identifier):
        for conversation in db.scalars(
            select(Conversation).where(Conversation.pair_key == pair_key(user.id, identifier))
        ):
            match = db.scalar(select(MatchConnection.id).where(
                MatchConnection.conversation_id == conversation.id,
                MatchConnection.status.in_(["active", "friends"]),
            ))
            allowed = allowed or bool(match and can_message(db, user.id, conversation))
    if not allowed or row is None or not row.photo_key:
        raise HTTPException(404, "Photo unavailable")
    try:
        return Response(media_path(row.photo_key).read_bytes(), media_type="image/jpeg")
    except OSError:
        raise HTTPException(404, "Photo unavailable") from None
