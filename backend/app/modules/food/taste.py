"""Personal taste model for the planner: content-based similarity over the user's own history.

Each dish becomes a sparse feature vector (stall, category, cuisine, tags, price band, macro
profile). The user's taste vector is the recency-weighted sum of dishes they logged plus their
favorites. Affinity = cosine(dish, taste), plus a bonus for want-to-try stalls and a penalty for
dishes eaten in the last two days. Everything stays server-side.

Hybrid layer (see recsys.py): item-to-item collaborative filtering from campus co-occurrence, a
popularity prior that fades as the user logs meals (cold start), and a seeded Thompson-sampling
exploration nudge for dishes the user has not tried. All three are additive, so with no campus
data the score is exactly the content-based one.
"""
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import select

from app.modules.auth.customization import own_food_profile
from app.modules.club.models import MealLog
from app.modules.food.models import Dish, Shop
from app.modules.food.recsys import CampusSignals, campus_signals

HALF_LIFE_DAYS = 14.0
FAVORITE_WEIGHT = 2.0
WANT_TO_TRY_BONUS = 0.35
RECENT_DAYS = 2
RECENT_PENALTY = 0.6
HISTORY_LIMIT = 200
CF_WEIGHT = 0.5  # item-item similarity to the user's own history, 0..1 before weighting
POPULARITY_WEIGHT = 0.25  # cold-start prior, scaled by (1 - personal share)
COLD_START_LOGS = 8  # logs at which personal evidence and campus prior weigh the same
EXPLORE_WEIGHT = 0.2  # Thompson draw minus its 0.5 midpoint: at most +/-0.1
CF_REASON = 0.3


def vendor_of(name: str) -> str | None:
    match = re.match(r"\[([^\]]+)\]", name)
    return match.group(1).strip() if match and match.group(1) != "DEMO" else None


def field_of(description: str, label: str) -> str | None:
    match = re.search(label + r":\s*([^|]+)", description or "")
    return match.group(1).strip().lower() if match else None


def features(dish) -> dict[str, float]:
    vector = {f"tag:{tag}": 0.5 for tag in dish.tags or ()}
    for key, value in (("stall", vendor_of(dish.name)),
                       ("category", field_of(dish.description, "Category")),
                       ("cuisine", field_of(dish.description, "Cuisine"))):
        if value:
            vector[f"{key}:{value.lower()}"] = 1.0
    vector[f"price:{min(dish.price_twd // 50, 4)}"] = 0.5
    if dish.kcal and dish.protein_g is not None:
        share = 4 * dish.protein_g / dish.kcal
        vector["macro:high-protein" if share >= 0.25 else "macro:carb-led"] = 0.5
        size = "light" if dish.kcal < 450 else "hearty" if dish.kcal > 800 else "regular"
        vector["size:" + size] = 0.5
    return vector


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    dot = sum(value * b.get(key, 0.0) for key, value in a.items())
    norm = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return dot / norm if norm else 0.0


@dataclass
class TasteProfile:
    vector: dict[str, float] = field(default_factory=dict)
    stall_visits: Counter = field(default_factory=Counter)
    want_to_try: set[str] = field(default_factory=set)
    recent_dish_ids: set[int] = field(default_factory=set)
    meals_logged: int = 0
    history: dict[int, float] = field(default_factory=dict)  # dish id -> recency/favorite weight
    signals: CampusSignals | None = None
    seed: str = ""

    def collaborative(self, dish_id: int) -> float:
        return self.signals.cf_score(self.history, dish_id) if self.signals else 0.0

    def affinity(self, dish) -> float:
        score = cosine(features(dish), self.vector) if self.vector else 0.0
        if self.signals:
            personal_share = len(self.history) / (len(self.history) + COLD_START_LOGS)
            score += CF_WEIGHT * self.collaborative(dish.id)
            prior = self.signals.popularity.get(dish.id, 0.0)
            score += (1 - personal_share) * POPULARITY_WEIGHT * prior
            if dish.id not in self.history:
                draw = self.signals.satisfaction_sample(dish.id, self.seed)
                if draw is not None:
                    score += EXPLORE_WEIGHT * (draw - 0.5)
        stall = vendor_of(dish.name)
        if stall and stall in self.want_to_try:
            score += WANT_TO_TRY_BONUS
        if dish.id in self.recent_dish_ids:
            score -= RECENT_PENALTY
        return score


def build_profile(db, user_id: str, today: date | None = None) -> TasteProfile:
    today = today or date.today()
    profile = TasteProfile()
    logs = db.execute(
        select(MealLog.dish_id, MealLog.meal_date)
        .where(MealLog.user_id == user_id, MealLog.deleted.is_(False))
        .order_by(MealLog.created_at.desc())
        .limit(HISTORY_LIMIT)
    ).all()
    food = own_food_profile(db, user_id)
    weights: Counter = Counter()
    for dish_id, meal_date in logs:
        try:
            days = max((today - date.fromisoformat(meal_date)).days, 0)
        except ValueError:
            continue
        weights[dish_id] += 0.5 ** (days / HALF_LIFE_DAYS)
        if days <= RECENT_DAYS:
            profile.recent_dish_ids.add(dish_id)
    for dish_id in food.favorite_dish_ids:
        weights[dish_id] += FAVORITE_WEIGHT
    dishes = {d.id: d for d in db.scalars(select(Dish).where(Dish.id.in_(list(weights)))).unique()}
    for dish_id, weight in weights.items():
        dish = dishes.get(dish_id)
        if dish is None:
            continue
        for key, value in features(dish).items():
            profile.vector[key] = profile.vector.get(key, 0.0) + weight * value
    for dish_id, _ in logs:
        if dish_id in dishes and (stall := vendor_of(dishes[dish_id].name)):
            profile.stall_visits[stall] += 1
    profile.meals_logged = len(logs)
    profile.history = {d: w for d, w in weights.items() if d in dishes}
    profile.signals = campus_signals(db, today)
    profile.seed = f"{user_id}:{today.isoformat()}"
    if food.want_to_try_shop_ids:
        shops = db.scalars(select(Shop).where(Shop.id.in_(food.want_to_try_shop_ids)))
        profile.want_to_try = {shop.name.split(" · ")[0] for shop in shops}
    return profile


def reasons(dishes, profile: TasteProfile) -> list[str]:
    """Short, honest reasons a plan fits this user (English UI text)."""
    found = []
    stalls = [s for s in dict.fromkeys(vendor_of(d.name) for d in dishes) if s]
    for stall in stalls:
        if stall in profile.want_to_try:
            found.append(f"{stall} is on your want-to-try list")
        elif profile.stall_visits[stall] >= 2:
            found.append(f"you often eat at {stall}")
        elif profile.meals_logged and not profile.stall_visits[stall]:
            found.append(f"something new: {stall}")
    if len(dishes) > 1 and len(stalls) == len(dishes):
        found.append(f"{len(stalls)} different stalls for variety")
    liked = [vendor_of(d.name) for d in dishes if profile.collaborative(d.id) >= CF_REASON]
    if liked and liked[0]:
        found.append(f"students with similar taste also order at {liked[0]}")
    if any(d.id in profile.recent_dish_ids for d in dishes):
        found.append("includes a dish you had in the last two days")
    return found
