from sqlalchemy import func, literal_column, or_, select
from sqlalchemy.orm import Session

from app.modules.food.models import Canteen, Dish
from app.modules.food.search import resolve_smart_query

SORT_ORDERS = {
    "id": (Dish.id.asc(),),
    "price_asc": (Dish.price_twd.asc(), Dish.id.asc()),
    "price_desc": (Dish.price_twd.desc(), Dish.id.asc()),
    "name": (Dish.name.asc(), Dish.id.asc()),
}


def dish_query(
    q: str = "",
    canteen_id: int | None = None,
    diet: str = "any",
    max_price_twd: int | None = None,
    min_price_twd: int | None = None,
    tag: str | None = None,
):
    query = select(Dish).join(Canteen).where(Dish.available.is_(True))
    # Every word must appear in the dish name, description or canteen name.
    for word in q.split():
        query = query.where(
            or_(
                Dish.name.contains(word, autoescape=True),
                Dish.description.contains(word, autoescape=True),
                Canteen.name.contains(word, autoescape=True),
            )
        )
    if canteen_id is not None:
        query = query.where(Dish.canteen_id == canteen_id)
    if diet == "vegan":
        query = query.where(Dish.diet == "vegan")
    elif diet == "vegetarian":
        query = query.where(Dish.diet.in_(["vegetarian", "vegan"]))
    if min_price_twd is not None:
        query = query.where(Dish.price_twd >= min_price_twd)
    if max_price_twd is not None:
        query = query.where(Dish.price_twd <= max_price_twd)
    if tag:
        query = query.where(
            select(1)
            .select_from(func.json_each(Dish.tags))
            .where(literal_column("value") == tag)
            .exists()
        )
    return query


def list_dishes(
    db: Session,
    *,
    q: str = "",
    canteen_id: int | None = None,
    diet: str = "any",
    min_price_twd: int | None = None,
    max_price_twd: int | None = None,
    tag: str | None = None,
    sort_by: str = "id",
    offset: int = 0,
    limit: int = 20,
):
    filters = dict(
        canteen_id=canteen_id,
        diet=diet,
        max_price_twd=max_price_twd,
        min_price_twd=min_price_twd,
        tag=tag,
    )
    query = dish_query(q=q, **filters)
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    if total == 0 and q.strip():
        # Fall back to acronym/typo-resolved words; multi-word expansions split into words.
        tokens = resolve_smart_query(db, q)
        if tokens:
            smart_q = dish_query(q=" ".join(tokens), **filters)
            smart_total = db.scalar(select(func.count()).select_from(smart_q.subquery()))
            if smart_total:
                query, total = smart_q, smart_total
    order = SORT_ORDERS.get(sort_by, (Dish.id.asc(),))
    items = list(db.scalars(query.order_by(*order).offset(offset).limit(limit)).unique())
    return items, total


def list_canteens(db: Session):
    return list(db.scalars(select(Canteen).order_by(Canteen.name, Canteen.id)))
