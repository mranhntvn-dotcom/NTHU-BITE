"""Food module-facing lookup for optional Social references."""
from fastapi import HTTPException

from app.modules.food.models import Canteen, Dish


def validate_reference(db, dish_id, canteen_id):
    dish = db.get(Dish, dish_id) if dish_id is not None else None
    canteen = db.get(Canteen, canteen_id) if canteen_id is not None else None
    if ((dish_id is not None and dish is None)
            or (canteen_id is not None and canteen is None)
            or (dish is not None and canteen is not None and dish.canteen_id != canteen.id)):
        raise HTTPException(422, "Dish or canteen reference is unavailable or mismatched")
