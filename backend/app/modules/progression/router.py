"""Authenticated frozen progression v1 routes."""

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select

from app.core.database import get_db
from app.core.rate_limit import AuthLimiter, RateLimitExceeded
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.progression import public, quests, schemas, service
from app.modules.progression.models import Unlock
from app.modules.progression.rules import MUTATION_LIMIT

router = APIRouter(
    prefix="/progress",
    tags=["progression"],
    responses={code: {"model": ErrorResponse} for code in (401, 404, 409, 422, 429)},
)
claim_limiter = AuthLimiter(limit=MUTATION_LIMIT)
buy_limiter = AuthLimiter(limit=MUTATION_LIMIT)


def locked_db(db=Depends(get_db), user=Depends(current_user)):
    # Auth SELECTs share the session; acquire the write lock before reconciliation.
    user_id = user.id
    db.rollback()
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    service.synchronize(db, user_id)
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise


def limited(limiter, user_id):
    try:
        limiter.check(user_id)
    except RateLimitExceeded:
        raise HTTPException(429, "Too many reward requests. Try again in a minute.") from None


@router.get("/me", response_model=schemas.Progress)
def me(db=Depends(locked_db), user=Depends(current_user)):
    return service.me(db, user.id)


@router.post("/me/seen", status_code=204)
def seen(data: schemas.SeenInput, db=Depends(locked_db), user=Depends(current_user)):
    now = service.now_seconds()
    for row in db.scalars(
        select(Unlock).where(Unlock.user_id == user.id, Unlock.key.in_(data.keys))
    ):
        if row.seen_at is None:
            row.seen_at = now
    return Response(status_code=204)


@router.get("/quests", response_model=schemas.Quests)
def list_quests(db=Depends(locked_db), user=Depends(current_user)):
    return quests.quests(db, user.id)


@router.post("/quests/{id}/claim", response_model=schemas.Claim)
def claim(id: str, db=Depends(locked_db), user=Depends(current_user)):
    limited(claim_limiter, user.id)
    return quests.claim(db, user.id, id)


@router.get("/stamps", response_model=schemas.Stamps)
def stamps(db=Depends(locked_db), user=Depends(current_user)):
    return service.stamps(db, user.id)


@router.get("/collection", response_model=schemas.Collection)
def collection(db=Depends(locked_db), user=Depends(current_user)):
    return service.collection(db, user.id)


@router.post("/shop/{key}/buy", response_model=schemas.Purchase)
def buy(key: str, db=Depends(locked_db), user=Depends(current_user)):
    limited(buy_limiter, user.id)
    return service.buy(db, user.id, key)


@router.post("/daily/claim", response_model=schemas.DailyClaim)
def claim_daily(db=Depends(locked_db), user=Depends(current_user)):
    limited(claim_limiter, user.id)
    return service.claim_daily(db, user.id)


@router.get("/shop", response_model=schemas.Shop)
def shop(db=Depends(locked_db), user=Depends(current_user)):
    return service.shop(db, user.id)


@router.get("/achievements", response_model=list[schemas.Achievement])
def achievements(db=Depends(locked_db), user=Depends(current_user)):
    return service.achievements(db, user.id)


@router.get("/leaderboard", response_model=schemas.Leaderboard)
def leaderboard(
    scope: Literal["friends", "faculty", "campus"] = "friends",
    period: Literal["season", "all"] = "season",
    db=Depends(locked_db),
    user=Depends(current_user),
):
    return public.leaderboard(db, user.id, scope, period)


@router.get("/visibility", response_model=schemas.Visibility)
def visibility(db=Depends(locked_db), user=Depends(current_user)):
    return service.visibility(db, user.id)


@router.put("/visibility", response_model=schemas.Visibility)
def save_visibility(
    data: schemas.VisibilityInput, db=Depends(locked_db), user=Depends(current_user)
):
    values = data.model_dump(exclude_unset=True)
    if any(v is None for v in values.values()):
        raise HTTPException(422, "Visibility flags must be true or false")
    return service.save_visibility(db, user.id, values)


@router.get(
    "/users/{id}/public", response_model=schemas.PublicProgress, response_model_exclude_unset=True
)
def public_progress(id: UUID, db=Depends(locked_db), user=Depends(current_user)):
    return public.public_progress(db, user.id, str(id))
