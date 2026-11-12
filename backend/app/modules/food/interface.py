"""Food module-facing lookup for optional Social references."""

from fastapi import HTTPException

from app.modules.food.models import Canteen, Dish, Shop


def validate_reference(db, dish_id, canteen_id):
    dish = db.get(Dish, dish_id) if dish_id is not None else None
    canteen = db.get(Canteen, canteen_id) if canteen_id is not None else None
    if ((dish_id is not None and dish is None)
            or (canteen_id is not None and canteen is None)
            or (dish is not None and canteen is not None and dish.canteen_id != canteen.id)):
        raise HTTPException(422, "Dish or canteen reference is unavailable or mismatched")


def dish_label(db, dish_id):
    """Name and price for a post's receipt line; None when the dish is gone."""
    dish = db.get(Dish, dish_id) if dish_id is not None else None
    return (dish.name, dish.price_twd) if dish is not None else None


def venue(db, identifier, *, gps=False):
    row = db.get(Canteen, identifier)
    if row is None:
        raise HTTPException(422, "Canteen unavailable")
    if gps and row.location is None:
        raise HTTPException(409, "Configure this canteen's GPS area before a meal invitation")
    return row


def shop_reference(db, shop_id, canteen_id):
    if shop_id is None:
        return None
    row = db.get(Shop, shop_id)
    if row is None or row.canteen_id != canteen_id:
        raise HTTPException(422, "Choose a shop inside the selected canteen")
    return row


def matching_catalog(db):
    """Stable catalog IDs/taxonomy for matching; no invented dish images or menu data."""
    from sqlalchemy import select

    return {
        "canteens": [{"id": r.id, "name": r.name} for r in db.scalars(select(Canteen))],
        "shops": [
            {"id": r.id, "name": r.name, "canteen_id": r.canteen_id}
            for r in db.scalars(select(Shop))
        ],
        "dishes": [
            {"id": r.id, "name": r.name, "canteen_id": r.canteen_id, "tags": r.tags}
            for r in db.scalars(select(Dish).where(Dish.available))
        ],
    }


def meal_log_snapshot(db, dish_id):
    """Catalog values for an actual meal log; unknown nutrition stays unknown."""
    dish = db.get(Dish, dish_id)
    if dish is None or not dish.available:
        raise HTTPException(422, "Choose an available dish from the menu")
    return {
        "dish_id": dish.id,
        "dish_name": dish.name,
        "canteen_id": dish.canteen_id,
        "canteen_name": dish.canteen.name,
        "price_twd": dish.price_twd,
        "calories_kcal": dish.kcal,
        "protein_g": dish.protein_g,
        "carbs_g": dish.carb_g,
        "fat_g": dish.fat_g,
        "nutrition_source": (
            "Demo catalog estimate" if dish.nutrition and dish.nutrition.is_demo
            else "Catalog estimate" if dish.nutrition else None
        ),
    }
