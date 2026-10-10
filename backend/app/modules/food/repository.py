from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.food.models import Canteen, Dish


def dish_query(
    q: str = "",
    canteen_id: int | None = None,
    diet: str = "any",
    max_price_twd: int | None = None,
):
    query = select(Dish).join(Canteen).where(Dish.available.is_(True))
    if q.strip():
        query = query.where(
            or_(
                Dish.name.contains(q.strip(), autoescape=True),
                Dish.description.contains(q.strip(), autoescape=True),
                Canteen.name.contains(q.strip(), autoescape=True),
            )
        )
    if canteen_id is not None:
        query = query.where(Dish.canteen_id == canteen_id)
    if diet == "vegan":
        query = query.where(Dish.diet == "vegan")
    elif diet == "vegetarian":
        query = query.where(Dish.diet.in_(["vegetarian", "vegan"]))
    if max_price_twd is not None:
        query = query.where(Dish.price_twd <= max_price_twd)
    return query


def list_dishes(
    db: Session,
    *,
    q: str = "",
    canteen_id: int | None = None,
    diet: str = "any",
    max_price_twd: int | None = None,
    offset: int = 0,
    limit: int = 20,
):
    query = dish_query(q, canteen_id, diet, max_price_twd)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = list(db.scalars(query.order_by(Dish.id).offset(offset).limit(limit)).unique())
    return items, total


def list_canteens(db: Session):
    return list(db.scalars(select(Canteen).order_by(Canteen.name, Canteen.id)))
