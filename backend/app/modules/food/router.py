from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.food.models import Dish
from app.modules.food.planner import MAX_CANDIDATES, Candidate, recommend
from app.modules.food.repository import dish_query, list_canteens, list_dishes
from app.modules.food.schemas import (
    CanteenResponse,
    Diet,
    DishPage,
    DishResponse,
    PlannerRequest,
    PlannerResponse,
    PlanResponse,
)

router = APIRouter(
    prefix="/food", tags=["food"], dependencies=[Depends(current_user)],
    responses={
        401: {"model": ErrorResponse, "description": "Authentication rejected"},
        422: {"model": ErrorResponse, "description": "Invalid input or catalog limit"},
    },
)


@router.get("/canteens", response_model=list[CanteenResponse])
def canteens(db: Session = Depends(get_db)):
    return list_canteens(db)


@router.get("/dishes", response_model=DishPage)
def dishes(
    q: str = Query(default="", max_length=100),
    canteen_id: int | None = Query(default=None, ge=1, le=2**63 - 1),
    diet: Diet = "any",
    max_price_twd: int | None = Query(default=None, ge=1, le=3000),
    offset: int = Query(default=0, ge=0, le=100000),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = list_dishes(
        db, q=q, canteen_id=canteen_id, diet=diet, max_price_twd=max_price_twd,
        offset=offset, limit=limit,
    )
    return DishPage(items=[DishResponse.model_validate(d) for d in items],
                    total=total, offset=offset, limit=limit)


@router.post("/planner", response_model=PlannerResponse)
def planner(data: PlannerRequest, db: Session = Depends(get_db)):
    query = dish_query(
        canteen_id=data.canteen_id, diet=data.diet, max_price_twd=data.budget_twd,
    ).order_by(Dish.id).limit(MAX_CANDIDATES + 1)
    candidates = list(db.scalars(query).unique())
    if len(candidates) > MAX_CANDIDATES:
        raise HTTPException(422, "Too many eligible dishes; narrow the canteen or dietary filter")
    try:
        plans = recommend(
            [
                Candidate(d.id, d.price_twd, d.diet, tuple(d.tags), d.available)
                for d in candidates
            ],
            data.budget_twd, data.meals, data.diet, tuple(data.preferred_tags),
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    indexed = {dish.id: dish for dish in candidates}
    options = [
        PlanResponse(
            dishes=[DishResponse.model_validate(indexed[i]) for i in plan.dish_ids],
            total_twd=plan.total_twd,
            remaining_twd=data.budget_twd - plan.total_twd,
            preference_matches=plan.preference_matches,
            explanation=(
                f"{data.meals} distinct meal(s) within your total budget; "
                f"{plan.preference_matches} preferred tag match(es). "
                "Diet labels describe catalog entries, not allergy guarantees."
            ),
        )
        for plan in plans
    ]
    return PlannerResponse(
        budget_twd=data.budget_twd, meals=data.meals, options=options,
        no_match_reason=(
            None if options else "No available combination meets this budget, meal count and diet."
        ),
    )
