from datetime import date
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.interface import account_name
from app.modules.club import service
from app.modules.club.models import ClubPreference, MealLog
from app.modules.club.schemas import (
    ClubStats,
    Leaderboard,
    MealLogInput,
    MealLogResponse,
    MealPage,
    Preferences,
)
from app.modules.food.interface import meal_log_snapshot
from app.modules.social.interface import can_view_profile

router = APIRouter(prefix="/club", tags=["club"])


def write_lock(db):
    # Authentication reads share the session: restart before obtaining SQLite's write lock.
    db.rollback()
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")


@router.post("/meals", response_model=MealLogResponse, status_code=201)
def log_meal(data: MealLogInput, db: Session = Depends(get_db), user=Depends(current_user)):
    user_id = user.id
    write_lock(db)
    prior = db.scalar(
        select(MealLog).where(MealLog.user_id == user_id, MealLog.client_key == data.client_key)
    )
    if prior:
        if (
            prior.deleted
            or prior.dish_id != data.dish_id
            or prior.meal_date != data.meal_date.isoformat()
            or prior.actual_spend_twd != data.actual_spend_twd
        ):
            raise HTTPException(
                409, "This retry key was already used for a different or removed meal"
            )
        return prior
    now = service.now_seconds()
    if data.meal_date > service.local_date(now):
        raise HTTPException(422, "Actual meals cannot be logged for a future Taiwan-local date")
    snapshot = meal_log_snapshot(db, data.dish_id)
    row = MealLog(
        id=str(uuid4()),
        user_id=user_id,
        client_key=data.client_key,
        dish_id=data.dish_id,
        meal_date=data.meal_date.isoformat(),
        actual_spend_twd=data.actual_spend_twd,
        snapshot=snapshot,
        created_at=now,
    )
    db.add(row)
    from app.modules.progression.interface import reconcile
    reconcile(db, user_id)
    db.commit()
    return row


@router.get("/meals", response_model=MealPage)
def meals(
    meal_date: date | None = Query(default=None, alias="date"),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    query = select(MealLog).where(MealLog.user_id == user.id, MealLog.deleted.is_(False))
    if meal_date is not None:
        query = query.where(MealLog.meal_date == meal_date.isoformat())
    return {
        "items": list(
            db.scalars(
                query.order_by(
                    MealLog.meal_date.desc(), MealLog.created_at.desc(), MealLog.id
                ).limit(limit)
            )
        )
    }


@router.delete("/meals/{identifier}", status_code=204)
def remove_meal(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    user_id = user.id
    write_lock(db)
    row = db.get(MealLog, identifier)
    if row is None or row.user_id != user_id:
        raise HTTPException(404, "Meal log unavailable")
    # Keep the consumed retry key so a delayed network retry cannot resurrect a deletion.
    row.deleted = True
    db.commit()
    return Response(status_code=204)


@router.get("/preferences", response_model=Preferences)
def preferences(db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.get(ClubPreference, user.id)
    return {
        "faculty": row.faculty if row else None,
        "leaderboard_opt_in": row.leaderboard_opt_in if row else False,
    }


@router.put("/preferences", response_model=Preferences)
def save_preferences(data: Preferences, db: Session = Depends(get_db), user=Depends(current_user)):
    user_id = user.id
    write_lock(db)
    row = db.get(ClubPreference, user_id)
    if row is None:
        row = ClubPreference(user_id=user_id)
        db.add(row)
    row.faculty = data.faculty
    row.leaderboard_opt_in = data.leaderboard_opt_in
    db.commit()
    return data


@router.get("/stats", response_model=ClubStats)
def club_stats(
    period: Literal["week", "month"] = "week",
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    user_id = user.id
    write_lock(db)
    value = service.stats(db, user_id, period)
    db.commit()
    return value


@router.get("/leaderboard", response_model=Leaderboard)
def leaderboard(
    scope: Literal["campus", "faculty"] = "campus",
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    user_id = user.id
    write_lock(db)
    own = db.get(ClubPreference, user_id)
    faculty = own.faculty if own else None
    if scope == "faculty" and not faculty:
        return {"scope": scope, "faculty": None, "items": []}
    from app.modules.progression.rules import level_for_xp
    from app.modules.progression.service import visibility
    items = []
    for preference in db.scalars(
        select(ClubPreference).where(ClubPreference.leaderboard_opt_in.is_(True))
    ):
        if scope == "faculty" and (preference.faculty or "").casefold() != faculty.casefold():
            continue
        if not visibility(db, preference.user_id)["show_level"]:
            continue
        if not can_view_profile(db, user.id, preference.user_id):
            continue
        cp = service.total_activity_points(db, preference.user_id)
        items.append(
            {
                "user_id": preference.user_id,
                "display_name": account_name(db, preference.user_id),
                "faculty": preference.faculty,
                "cp": cp,
                "level": level_for_xp(cp),
                "is_self": preference.user_id == user.id,
            }
        )
    db.commit()
    items.sort(key=lambda row: (-row["cp"], row["user_id"]))
    return {
        "scope": scope,
        "faculty": faculty if scope == "faculty" else None,
        "items": [{"rank": n + 1, **row} for n, row in enumerate(items[:limit])],
    }
