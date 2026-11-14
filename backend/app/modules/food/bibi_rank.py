"""Bibi best-match ranking: meal-only filter, scoring and short server-checked reasons."""

import re
from datetime import date, timedelta

from sqlalchemy import select

from app.modules.club.models import MealLog
from app.modules.food.taste import TasteProfile, field_of, vendor_of

NOVELTY_DAYS = 14
PER_STALL = 2
# Categories left out of results unless the prompt asks for them.
EXTRA_WORDS = {
    "drink": r"\b(drinks?|tea|coffee|juice|boba)\b",
    "drinks": r"\b(drinks?|tea|coffee|juice|boba)\b",
    "dessert": r"\b(dessert|sweet|boba)\b",
    "addon": r"\b(add-?ons?|extras?|topping)s?\b",
}


# An avoid word stands for a family of dish-name words; each matched family costs 3 once.
SPICY = frozenset({"spicy", "chili", "chilli", "mala", "sichuan", "szechuan", "kimchi",
                   "hot pot", "pepper"})
FRIED = frozenset({"fried", "karaage", "crispy", "tempura", "katsu", "cutlet", "deep-fried",
                   "popcorn chicken", "fritter"})
AVOID_GROUPS = {**dict.fromkeys(("spicy", "chili", "chilli", "mala", "hot"), SPICY),
                **dict.fromkeys(("fried", "oily", "greasy", "crispy"), FRIED)}


def avoid_hits(name: str, avoid) -> int:
    groups = {AVOID_GROUPS.get(word, frozenset({word})) for word in avoid}
    return sum(any(term in name for term in group) for group in groups)


def category_of(dish) -> str | None:
    return field_of(dish.description, "Category")


def meal_only(dishes, prompt: str, query: str = "") -> list:
    text = f"{prompt} {query}".lower()
    asked = {cat for cat, pattern in EXTRA_WORDS.items() if re.search(pattern, text)}
    return [d for d in dishes if category_of(d) not in EXTRA_WORDS or category_of(d) in asked]


def recent_dish_ids(db, user_id: str, today: date | None = None) -> set[int]:
    since = ((today or date.today()) - timedelta(days=NOVELTY_DAYS)).isoformat()
    return set(
        db.scalars(
            select(MealLog.dish_id).where(
                MealLog.user_id == user_id, MealLog.deleted.is_(False), MealLog.meal_date >= since
            )
        )
    )


def matched_prefer(dish, intent) -> list[str]:
    text = f"{dish.name} {dish.description or ''}".lower()
    return [word for word in dict.fromkeys(intent.prefer) if word in text]


def score(dish, intent, profile: TasteProfile, recent: set[int]) -> float:
    hits = len(matched_prefer(dish, intent))
    total = 3.0 + 0.5 * (hits - 1) if hits else 0.0  # extra meats add only a little
    total -= 3.0 * avoid_hits(dish.name.lower(), intent.avoid)
    if intent.cuisine and field_of(dish.description, "Cuisine") == intent.cuisine:
        total += 1.5
    low, high = intent.min_price_twd, intent.max_price_twd
    if low is not None and high is not None:
        total += 1.0 if low <= dish.price_twd <= high else 0.0
    elif high is not None and dish.price_twd >= 0.5 * high:
        total += dish.price_twd / high
    total += max(-1.0, min(1.0, profile.affinity(dish)))
    if intent.novelty:
        stall = vendor_of(dish.name)
        if stall and not profile.stall_visits[stall]:
            total += 1.0
        if dish.id in recent:
            total -= 2.0
    return total


def pick(dishes: list, limit: int) -> list:
    """`dishes` is already sorted best first; at most PER_STALL per stall, then fill."""
    chosen, spare, seen = [], [], {}
    for dish in dishes:
        stall = vendor_of(dish.name)
        if stall is None or seen.get(stall, 0) < PER_STALL:
            chosen.append(dish)
            seen[stall] = seen.get(stall, 0) + 1
        else:
            spare.append(dish)
    return (chosen + spare)[:limit]


def best_match(dishes: list, intent, profile: TasteProfile, recent: set[int], limit: int) -> list:
    # shortcut: scores every filtered row in Python (<= ~1.1k dishes);
    # move to SQL if the catalog grows 10x
    ranked = sorted(
        dishes, key=lambda d: (-score(d, intent, profile, recent), d.price_twd, d.id)
    )
    return pick(ranked, limit)


def reasons_for(dish, intent, profile: TasteProfile | None) -> list[str]:
    found = []
    low, high = intent.min_price_twd, intent.max_price_twd
    if low is not None and high is not None and low <= dish.price_twd <= high:
        found.append(f"within NT${low}–{high}")
    elif high is not None and low is None:
        found.append(f"under NT${high}")
    if words := matched_prefer(dish, intent):
        found.append(f"has {words[0]}")
    if intent.cuisine and field_of(dish.description, "Cuisine") == intent.cuisine:
        found.append(intent.cuisine.capitalize())
    stall = vendor_of(dish.name)
    if (
        intent.novelty and profile is not None and profile.meals_logged
        and stall and not profile.stall_visits[stall]
    ):
        found.append("new stall for you")
    return found[:3]
