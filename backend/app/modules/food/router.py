import time
from datetime import date, datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.models import User
from app.modules.food.hours import TAIPEI
from app.modules.food.models import DailyPlan, Dish
from app.modules.food.planner import Candidate, recommend
from app.modules.food.repository import dish_query, list_canteens, list_dishes
from app.modules.food.schemas import (
    CanteenResponse,
    DailyMealSlot,
    DailyPlanResponse,
    DailyPlanSaveRequest,
    DayScheduleSummary,
    Diet,
    DishPage,
    DishResponse,
    PlannerRequest,
    PlannerResponse,
    PlanResponse,
    SortOption,
    Tag,
)
from app.modules.food.taste import build_profile, field_of, reasons, vendor_of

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
    min_price_twd: int | None = Query(default=None, ge=1, le=3000),
    max_price_twd: int | None = Query(default=None, ge=1, le=3000),
    tag: Tag | None = Query(default=None),
    sort_by: SortOption = Query(default="id"),
    offset: int = Query(default=0, ge=0, le=100000),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    if min_price_twd is not None and max_price_twd is not None and min_price_twd > max_price_twd:
        raise HTTPException(422, "Minimum price cannot exceed maximum price")
    items, total = list_dishes(
        db,
        q=q,
        canteen_id=canteen_id,
        diet=diet,
        min_price_twd=min_price_twd,
        max_price_twd=max_price_twd,
        tag=tag,
        sort_by=sort_by,
        offset=offset,
        limit=limit,
    )
    return DishPage(items=[DishResponse.model_validate(d) for d in items],
                    total=total, offset=offset, limit=limit)


@router.get("/dishes/{dish_id}", response_model=DishResponse)
def dish(dish_id: int = Path(ge=1, le=2**63 - 1), db: Session = Depends(get_db)):
    """One available catalog dish, e.g. to confirm a BITE Vision suggestion."""
    found = db.get(Dish, dish_id)
    if found is None or not found.available:
        raise HTTPException(404, "Dish not found")
    return DishResponse.model_validate(found)


@router.post("/planner", response_model=PlannerResponse)
def planner(
    data: PlannerRequest, user: User = Depends(current_user), db: Session = Depends(get_db),
):
    query = dish_query(
        canteen_id=data.canteen_id, diet=data.diet, max_price_twd=data.budget_twd,
    ).order_by(Dish.id)
    candidates = list(db.scalars(query).unique())
    taste = build_profile(db, user.id, today=datetime.now(TAIPEI).date())
    meals = len(data.slots) or data.meals
    meal_words = " + ".join(data.slots).capitalize() if data.slots else f"{meals} distinct meal(s)"
    try:
        plans = recommend(
            [
                Candidate(
                    d.id,
                    d.price_twd,
                    d.diet,
                    tuple(d.tags),
                    d.available,
                    d.kcal,
                    d.protein_g,
                    d.carb_g,
                    d.fat_g,
                    field_of(d.description, "Category"),
                    vendor_of(d.name),
                    taste.affinity(d),
                    d.name,
                )
                for d in candidates
            ],
            data.budget_twd,
            meals,
            data.diet,
            tuple(data.preferred_tags),
            mode=data.mode,
            target_kcal=data.target_kcal,
            slots=tuple(data.slots),
            diversity=True,
            recent_dishes=taste.recent_dish_ids,
            rotation_seed=taste.seed,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    indexed = {dish.id: dish for dish in candidates}

    def plan_explanation(plan):
        why = reasons([indexed[i] for i in plan.dish_ids], taste)
        base = mode_explanation(plan)
        return base + (" Why: " + "; ".join(why[:3]) + "." if why else "")

    def mode_explanation(plan):
        if plan.mode == "survival":
            eff = round((plan.total_kcal or 0) / max(plan.total_twd, 1), 1)
            return (
                f"End-of-month saver: {plan.total_kcal or '—'} kcal "
                f"for NT$ {plan.total_twd} ({eff} kcal/NT$). "
                "Maximize calories per TWD."
            )
        elif plan.mode == "nutrition":
            return (
                f"Protein priority: {plan.total_protein_g or 0}g protein "
                f"within a budget of NT$ {data.budget_twd}."
            )
        elif plan.mode == "calories":
            target = data.target_kcal if data.target_kcal is not None else 650 * meals
            diff = abs((plan.total_kcal or target) - target)
            return (
                f"Calorie target: {plan.total_kcal or '—'} kcal "
                f"({diff} kcal from the target of {target} kcal)."
            )
        elif plan.mode == "budget":
            return f"Cost saver: NT$ {plan.total_twd} total for {meals} meal(s)."
        return (
            f"{meal_words} within your total budget"
            + (f"; {plan.preference_matches} preferred tag match(es)"
               if data.preferred_tags else "")
            + (f"; {plan.total_kcal} kcal, {plan.total_protein_g} g protein"
               if plan.total_kcal else "")
            + ". Diet labels describe catalog entries, not allergy guarantees."
        )

    options = [
        PlanResponse(
            dishes=[DishResponse.model_validate(indexed[i]) for i in plan.dish_ids],
            total_twd=plan.total_twd,
            remaining_twd=data.budget_twd - plan.total_twd,
            preference_matches=plan.preference_matches,
            total_kcal=plan.total_kcal,
            total_protein_g=plan.total_protein_g,
            total_carb_g=plan.total_carb_g,
            total_fat_g=plan.total_fat_g,
            mode=plan.mode,
            explanation=plan_explanation(plan),
            meal_slots=list(plan.slots),
        )
        for plan in plans
    ]
    return PlannerResponse(
        budget_twd=data.budget_twd,
        meals=meals,
        mode=data.mode,
        options=options,
        no_match_reason=(
            None if options else "No available combination meets this budget, meal count and diet."
        ),
    )


def validate_plan_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HTTPException(422, "Choose a valid calendar date (YYYY-MM-DD)") from None


@router.get("/plans/daily", response_model=DailyPlanResponse | None)
def get_daily_plan(
    date: str = Query(pattern=r"^\d{4}-\d{2}-\d{2}$"),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    validate_plan_date(date)
    plan = db.scalar(
        select(DailyPlan).where(
            DailyPlan.user_id == user.id,
            DailyPlan.plan_date == date,
        )
    )
    if not plan:
        return None
    dish_ids = [slot["dish_id"] for slot in plan.meal_slots]
    dishes = {d.id: d for d in db.scalars(select(Dish).where(Dish.id.in_(dish_ids))).unique()}
    slots = []
    for s in plan.meal_slots:
        dish = dishes.get(s["dish_id"])
        if dish:
            slots.append(
                DailyMealSlot(
                    slot=s.get("slot", "meal"),
                    dish=DishResponse.model_validate(dish),
                )
            )
    return DailyPlanResponse(
        id=plan.id,
        plan_date=plan.plan_date,
        budget_twd=plan.budget_twd,
        total_twd=plan.total_twd,
        remaining_twd=plan.budget_twd - plan.total_twd,
        total_kcal=plan.total_kcal,
        total_protein_g=plan.total_protein_g,
        total_carb_g=plan.total_carb_g,
        total_fat_g=plan.total_fat_g,
        mode=plan.mode,
        dishes=[s.dish for s in slots],
        meal_slots=slots,
        created_at=plan.created_at,
        updated_at=plan.updated_at,
    )


@router.put("/plans/daily", response_model=DailyPlanResponse)
def save_daily_plan(
    data: DailyPlanSaveRequest,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    validate_plan_date(data.plan_date)
    if any(not 1 <= dish_id <= 2**63 - 1 for dish_id in data.dish_ids):
        raise HTTPException(422, "One or more selected dishes do not exist")
    dishes = list(db.scalars(select(Dish).where(Dish.id.in_(data.dish_ids))).unique())
    if len(dishes) != len(set(data.dish_ids)):
        raise HTTPException(422, "One or more selected dishes do not exist")
    dish_map = {d.id: d for d in dishes}
    dishes = [dish_map[dish_id] for dish_id in data.dish_ids]

    total_twd = sum(d.price_twd for d in dishes)
    has_kcal = any(d.kcal is not None for d in dishes)
    total_kcal = sum(d.kcal for d in dishes if d.kcal is not None) if has_kcal else None
    has_prot = any(d.protein_g is not None for d in dishes)
    total_protein_g = (
        round(sum(d.protein_g for d in dishes if d.protein_g is not None), 1)
        if has_prot else None
    )
    has_carb = any(d.carb_g is not None for d in dishes)
    total_carb_g = (
        round(sum(d.carb_g for d in dishes if d.carb_g is not None), 1)
        if has_carb else None
    )
    has_fat = any(d.fat_g is not None for d in dishes)
    total_fat_g = (
        round(sum(d.fat_g for d in dishes if d.fat_g is not None), 1)
        if has_fat else None
    )

    slot_names = ["breakfast", "lunch", "dinner", "snack"]
    slots_data = []
    if data.meal_slots:
        slots_data = [
            {"slot": s.slot, "dish_id": s.dish_id}
            for s in data.meal_slots if s.dish_id in dish_map
        ]
    else:
        for idx, d_id in enumerate(data.dish_ids):
            slot_name = slot_names[idx] if idx < len(slot_names) else "snack"
            slots_data.append({"slot": slot_name, "dish_id": d_id})

    now = int(time.time())
    existing = db.scalar(
        select(DailyPlan).where(
            DailyPlan.user_id == user.id,
            DailyPlan.plan_date == data.plan_date,
        )
    )
    if existing:
        existing.budget_twd = data.budget_twd
        existing.total_twd = total_twd
        existing.total_kcal = total_kcal
        existing.total_protein_g = total_protein_g
        existing.total_carb_g = total_carb_g
        existing.total_fat_g = total_fat_g
        existing.mode = data.mode
        existing.meal_slots = slots_data
        existing.updated_at = now
        plan = existing
    else:
        plan = DailyPlan(
            id=str(uuid4()),
            user_id=user.id,
            plan_date=data.plan_date,
            budget_twd=data.budget_twd,
            total_twd=total_twd,
            total_kcal=total_kcal,
            total_protein_g=total_protein_g,
            total_carb_g=total_carb_g,
            total_fat_g=total_fat_g,
            mode=data.mode,
            meal_slots=slots_data,
            created_at=now,
            updated_at=now,
        )
        db.add(plan)
    db.commit()
    db.refresh(plan)

    slots_res = [
        DailyMealSlot(slot=s["slot"], dish=DishResponse.model_validate(dish_map[s["dish_id"]]))
        for s in slots_data
        if s["dish_id"] in dish_map
    ]
    return DailyPlanResponse(
        id=plan.id,
        plan_date=plan.plan_date,
        budget_twd=plan.budget_twd,
        total_twd=plan.total_twd,
        remaining_twd=plan.budget_twd - plan.total_twd,
        total_kcal=plan.total_kcal,
        total_protein_g=plan.total_protein_g,
        total_carb_g=plan.total_carb_g,
        total_fat_g=plan.total_fat_g,
        mode=plan.mode,
        dishes=[s.dish for s in slots_res],
        meal_slots=slots_res,
        created_at=plan.created_at,
        updated_at=plan.updated_at,
    )


@router.delete("/plans/daily", status_code=204)
def delete_daily_plan(
    date: str = Query(pattern=r"^\d{4}-\d{2}-\d{2}$"),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    validate_plan_date(date)
    plan = db.scalar(
        select(DailyPlan).where(
            DailyPlan.user_id == user.id,
            DailyPlan.plan_date == date,
        )
    )
    if plan:
        db.delete(plan)
        db.commit()
    return None


@router.get("/plans/schedule", response_model=list[DayScheduleSummary])
def get_schedule_summary(
    start_date: str = Query(pattern=r"^\d{4}-\d{2}-\d{2}$"),
    end_date: str = Query(pattern=r"^\d{4}-\d{2}-\d{2}$"),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    start, end = validate_plan_date(start_date), validate_plan_date(end_date)
    # The planner asks for 35 days around the selected date.
    if not 0 <= (end - start).days <= 62:
        raise HTTPException(422, "Choose an ordered date range of at most 62 days")
    plans = list(
        db.scalars(
            select(DailyPlan).where(
                DailyPlan.user_id == user.id,
                DailyPlan.plan_date >= start_date,
                DailyPlan.plan_date <= end_date,
            ).order_by(DailyPlan.plan_date)
        )
    )
    return [
        DayScheduleSummary(
            date=p.plan_date,
            total_twd=p.total_twd,
            total_kcal=p.total_kcal,
            meals_count=len(p.meal_slots),
        )
        for p in plans
    ]
