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
