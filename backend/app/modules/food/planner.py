"""Budget-constrained meal planning: smart shortlist + exact selection, no external libraries.

Each eligible dish gets a relevance score (nutrition fit per meal, protein, value per NT$ and the
user's taste affinity from app.modules.food.taste). Large catalogs are shortlisted by that score,
then an exact dynamic program picks distinct dishes within the budget.
"""
import math
import re
from dataclasses import dataclass
from hashlib import blake2b

import numpy as np

DIETS = frozenset({"any", "vegetarian", "vegan"})
DISH_DIETS = frozenset({"omnivore", "vegetarian", "vegan"})
PREFERENCE_TAGS = frozenset({"rice", "noodles", "soup", "light", "comfort"})
MAX_CANDIDATES = 300  # shortlist size fed to the exact search
CHEAP_RESERVE = 60  # cheapest dishes always kept so a tight budget still finds a plan
NON_MEAL = frozenset({"drink", "drinks", "addon", "dessert", "snack"})  # not a meal alone
DEFAULT_MEAL_KCAL = 650
# Meal floor: a planned meal must be a real meal, not a side. Known kcal wins, else price decides.
MIN_MEAL_KCAL = {"breakfast": 200, "lunch": 300, "dinner": 300, None: 250}
MIN_MEAL_PRICE_UNKNOWN_KCAL = 30  # lunch/dinner only
EXTRA_NAME = re.compile(r"add-?ons?|upgrade|substitution|\bextras?\b|加購|加料", re.I)
VENDOR_REPEAT_PENALTY = 0.3
DIVERSITY_STATES = 4  # plans kept per total cost when diversifying (1 = the exact single best)
DIVERSITY_POOL = 80  # mode-ranked plans the diversity step may choose from
DIVERSITY_THETA = 2.0  # quality = exp(theta * normalised utility); higher = closer to mode order
RECENT_MEAL_PENALTY = 0.45
ROTATION_SPREAD = 0.12
# Share of the day's calories per named meal, and dish categories that suit each slot.
SLOT_KCAL_SHARE = {"breakfast": 0.25, "lunch": 0.40, "dinner": 0.35}
BREAKFAST_FOOD = frozenset({"toast", "sandwich", "submarine", "burger", "omelet", "pancake", "bao",
                            "mantou", "congee", "bread", "wrap"})
MAIN_FOOD = frozenset({"rice", "noodle", "noodles", "pasta", "curry", "soup", "dumpling",
                       "dumplings", "combo", "salad"})
SLOT_CANDIDATES = 120  # per-slot shortlist; the slot search is O(budget x this x slots)
# Weights of (calorie fit, protein, kcal per NT$, taste affinity) per planner mode.
WEIGHTS = {
    "balanced": (0.35, 0.25, 0.10, 0.30),
    "budget": (0.20, 0.10, 0.40, 0.30),
    "nutrition": (0.20, 0.50, 0.05, 0.25),
    "calories": (0.60, 0.15, 0.05, 0.20),
    "survival": (0.10, 0.15, 0.60, 0.15),
}


MODES = frozenset({"balanced", "budget", "nutrition", "calories", "survival"})


@dataclass(frozen=True)
class Candidate:
    id: int
    price_twd: int
    diet: str
    tags: tuple[str, ...] = ()
    available: bool = True
    kcal: int | None = None
    protein_g: float | None = None
    carb_g: float | None = None
    fat_g: float | None = None
    category: str | None = None
    vendor: str | None = None
    affinity: float = 0.0
    name: str = ""


@dataclass(frozen=True)
class Plan:
    dish_ids: tuple[int, ...]
    total_twd: int
    preference_matches: int
    total_kcal: int | None = None
    total_protein_g: float | None = None
    total_carb_g: float | None = None
    total_fat_g: float | None = None
    mode: str = "balanced"
    slots: tuple[str, ...] = ()


def slot_fit(candidate: Candidate, slot: str) -> float:
    category = (candidate.category or "").lower()
    if slot == "breakfast":
        return 0.6 if category in BREAKFAST_FOOD else -0.3 if category in MAIN_FOOD else 0.0
    return 0.2 if category in MAIN_FOOD else -0.4 if category in BREAKFAST_FOOD else 0.0


def is_meal(candidate: Candidate, slot: str | None = None) -> bool:
    if candidate.kcal is not None:
        return candidate.kcal >= MIN_MEAL_KCAL[slot]
    return slot not in ("lunch", "dinner") or candidate.price_twd >= MIN_MEAL_PRICE_UNKNOWN_KCAL


def matches_diet(dish_diet: str, requested: str) -> bool:
    if requested not in DIETS or dish_diet not in DISH_DIETS:
        raise ValueError("Unsupported dietary filter")
    return (
        requested == "any"
        or dish_diet == requested
        or requested == "vegetarian" and dish_diet == "vegan"
    )


def relevance(candidate: Candidate, mode: str, meal_kcal: float) -> float:
    """0..~1.3 score; unknown nutrition is neutral (0.5) so it neither wins nor loses."""
    fit_w, protein_w, value_w, taste_w = WEIGHTS[mode]
    kcal, protein = candidate.kcal, candidate.protein_g
    fit = 0.5 if kcal is None else math.exp(-(((kcal - meal_kcal) / (0.35 * meal_kcal)) ** 2))
    protein_score = 0.5 if protein is None else min(protein / 35.0, 1.0)
    value = 0.5 if kcal is None else min(kcal / candidate.price_twd / 10.0, 1.0)
    return fit_w * fit + protein_w * protein_score + value_w * value + taste_w * candidate.affinity


def shortlist(eligible: list[Candidate], scores: dict[int, float],
              size: int = MAX_CANDIDATES) -> list[Candidate]:
    """Best-scored dishes plus the cheapest reserve (a fifth), at most `size`, deterministic."""
    if len(eligible) <= size:
        return eligible
    ranked = sorted(eligible, key=lambda c: (-scores[c.id], c.id))
    keep = {c.id for c in ranked[: size - size // 5]}
    for c in sorted(eligible, key=lambda c: (c.price_twd, c.id)):
        if len(keep) >= size:
            break
        keep.add(c.id)
    return [c for c in eligible if c.id in keep]


def plan_similarity(a: "Plan", b: "Plan", vendors: dict[int, str | None]) -> float:
    """Tanimoto (Jaccard) similarity of dishes and of stalls; both are positive semi-definite."""
    if a is b:
        return 1.0
    da, db = set(a.dish_ids), set(b.dish_ids)
    va = {vendors.get(i) for i in da} - {None}
    vb = {vendors.get(i) for i in db} - {None}
    stalls = len(va & vb) / len(va | vb) if va | vb else 0.0
    return 0.5 * len(da & db) / len(da | db) + 0.5 * stalls


def diversify(plans: list["Plan"], limit: int, vendors: dict[int, str | None],
              utility: dict[tuple[int, ...], float], recent_dishes: set[int] | frozenset[int],
              daily_adjustment: dict[int, float]) -> list["Plan"]:
    """Pick `limit` plans by greedy MAP inference of a determinantal point process.

    DPPs trade quality against redundancy (Chen, Zhang & Zhou, NeurIPS 2018 fast greedy MAP;
    Wilhelm et al., CIKM 2018, diversified recommendations at YouTube). Quality is the mode's own
    objective (cost, protein, kcal fit, kcal per NT$ or smart score) normalised over the pool, so
    logged meals and the daily rotation then help choose among the alternatives.
    The mode's best plan is always option one.
    """
    pool = plans[:DIVERSITY_POOL]
    if limit == 1 or len(pool) < 2:
        return pool[:limit]
    raw = np.array([utility[p.dish_ids] for p in pool], dtype=float)
    spread = raw.max() - raw.min()
    normalised = (raw - raw.min()) / spread if spread else np.ones(len(pool))
    variety = np.array([
        sum(daily_adjustment[dish_id] for dish_id in plan.dish_ids) / len(plan.dish_ids)
        - len(recent_dishes.intersection(plan.dish_ids)) / len(plan.dish_ids)
        for plan in pool
    ])
    quality = np.exp(DIVERSITY_THETA * normalised + variety)
    similarity = np.array([[plan_similarity(a, b, vendors) for b in pool] for a in pool])
    kernel = quality[:, None] * similarity * quality[None, :]
    chosen = [0]
    while len(chosen) < min(limit, len(pool)):
        def gain(i):
            picked = chosen + [i]
            return (np.linalg.det(kernel[np.ix_(picked, picked)]), -i)
        chosen.append(max((i for i in range(len(pool)) if i not in chosen), key=gain))
    return [pool[i] for i in chosen]


def recommend(
    candidates: list[Candidate],
    budget_twd: int,
    meals: int = 1,
    diet: str = "any",
    preferred_tags: tuple[str, ...] = (),
    limit: int = 3,
    mode: str = "balanced",
    target_kcal: int | None = None,
    slots: tuple[str, ...] = (),
    diversity: bool = False,
    recent_dishes: set[int] | frozenset[int] = frozenset(),
    rotation_seed: str = "",
) -> list[Plan]:
    """Multi-objective budget, calorie and nutrition constrained meal selection.

    Modes supported:
    - balanced: Maximize relevance, including preference tags and meal variety.
    - budget: Minimize total cost, maximize preference tags, deterministic IDs.
    - nutrition: Maximize protein content within budget, then preference tags and cost.
    - calories: Minimize difference to target kcal within budget, then tags and cost.
    - survival: Maximize calorie-per-TWD efficiency within tight student budget.

    Every mode uses the smart score (tag matches + relevance) as its first tie-breaker.
    With `slots` (e.g. ("breakfast", "dinner")) one dish is chosen per named meal, in that order,
    with that meal's share of the calories and slot-suited dishes preferred.
    With `diversity`, options two and three are chosen by a DPP so they differ from option one
    (and each other) in dishes and stalls instead of swapping a single side.
    A rotation seed is stable for one user and day; recently logged dishes remain eligible.
    """
    if slots:
        if len(set(slots)) != len(slots) or not set(slots) <= SLOT_KCAL_SHARE.keys():
            raise ValueError("Choose each of breakfast, lunch or dinner at most once")
        meals = len(slots)
    if type(budget_twd) is not int or not 1 <= budget_twd <= 3000:
        raise ValueError("Total budget must be a whole TWD amount from 1 to 3000")
    if type(meals) is not int or not 1 <= meals <= 3:
        raise ValueError("Choose 1 to 3 meals")
    if diet not in DIETS:
        raise ValueError("Unsupported dietary filter")
    if type(limit) is not int or not 1 <= limit <= 3:
        raise ValueError("Choose 1 to 3 alternatives")
    if mode not in MODES:
        raise ValueError("Unsupported planner mode")
    if target_kcal is not None and (type(target_kcal) is not int or not 100 <= target_kcal <= 5000):
        raise ValueError("Target kcal must be an integer between 100 and 5000")

    preferences = frozenset(preferred_tags)
    if not preferences <= PREFERENCE_TAGS:
        raise ValueError("Unsupported preference tag")

    ids = set()
    eligible = []
    for candidate in candidates:
        if type(candidate.id) is not int or candidate.id <= 0 or candidate.id in ids:
            raise ValueError("Candidate IDs must be unique positive integers")
        ids.add(candidate.id)
        if type(candidate.price_twd) is not int or not 1 <= candidate.price_twd <= 3000:
            raise ValueError("Dish prices must be whole TWD amounts from 1 to 3000")
        if candidate.diet not in DISH_DIETS:
            raise ValueError("Unsupported dish diet")
        if (
            candidate.available
            and candidate.price_twd <= budget_twd
            and matches_diet(candidate.diet, diet)
            and (candidate.category or "").lower() not in NON_MEAL
            and not EXTRA_NAME.search(candidate.name)
            and (slots or is_meal(candidate))
        ):
            eligible.append(candidate)
    if len(eligible) < meals:
        return []

    default_target_kcal = target_kcal if target_kcal is not None else DEFAULT_MEAL_KCAL * meals
    meal_kcal = default_target_kcal / meals
    daily_adjustment = dict.fromkeys((c.id for c in eligible), 0.0)
    if rotation_seed:
        for dish_id in daily_adjustment:
            digest = blake2b(f"{rotation_seed}:{dish_id}".encode(), digest_size=4).digest()
            fraction = int.from_bytes(digest, "big") / 0xFFFFFFFF
            daily_adjustment[dish_id] = ROTATION_SPREAD * (fraction - 0.5)
    variety_score = {
        dish_id: adjustment - RECENT_MEAL_PENALTY * (dish_id in recent_dishes)
        for dish_id, adjustment in daily_adjustment.items()
    }
    smart = {
        c.id: len(preferences.intersection(c.tags)) + relevance(c, mode, meal_kcal)
        + variety_score[c.id]
        for c in eligible
    }
    if not slots:
        eligible = shortlist(eligible, smart)
    cand_map = {c.id: c for c in eligible}

    def state_score(value: float, path: tuple[int, ...]) -> tuple:
        value = round(value, 6)
        if mode == "nutrition":
            prot = sum(cand_map[i].protein_g or 0.0 for i in path)
            return (round(prot, 1), value)
        elif mode == "calories":
            tot_kcal = sum(cand_map[i].kcal or 0 for i in path)
            return (-abs(tot_kcal - default_target_kcal), value)
        elif mode == "survival":
            tot_kcal = sum(cand_map[i].kcal or 0 for i in path)
            cost = sum(cand_map[i].price_twd for i in path)
            return (tot_kcal / max(cost, 1), value)
        return (value,)

    per_cost = DIVERSITY_STATES if diversity else 1

    def rank(state):
        return tuple(-x for x in state_score(state[0], state[2])), state[2]

    def keep_better(table, cost, state):
        """Keep the best `per_cost` states per total cost (best score, then lowest ids)."""
        bucket = table.setdefault(cost, [])
        if any(old[2] == state[2] for old in bucket):
            return
        bucket.append(state)
        bucket.sort(key=rank)
        del bucket[per_cost:]

    def flatten(table):
        return [(cost, *state) for cost, bucket in list(table.items()) for state in bucket]

    def repeat_penalty(candidate, path):
        if candidate.vendor and any(cand_map[i].vendor == candidate.vendor for i in path):
            return VENDOR_REPEAT_PENALTY  # variety across the day's meals
        return 0.0

    # Per meal count: total cost -> best (smart value, tag matches, dish ids); exact over the
    # shortlist. One state per cost normally; a few when diversifying, so the DPP has real choice.
    states: list[dict[int, list[tuple[float, int, tuple[int, ...]]]]] = [
        {} for _ in range(meals + 1)
    ]
    states[0][0] = [(0.0, 0, ())]
    if slots:
        share = sum(SLOT_KCAL_SHARE[slot] for slot in slots)
        for index, slot in enumerate(slots):
            slot_kcal = default_target_kcal * SLOT_KCAL_SHARE[slot] / share
            scores = {c.id: len(preferences.intersection(c.tags)) + relevance(c, mode, slot_kcal)
                      + slot_fit(c, slot) + variety_score[c.id] for c in eligible}
            pool = shortlist([c for c in eligible if is_meal(c, slot)], scores, SLOT_CANDIDATES)
            for cost, value, matches, path in flatten(states[index]):
                for candidate in pool:
                    new_cost = cost + candidate.price_twd
                    if new_cost > budget_twd or candidate.id in path:
                        continue
                    gain = scores[candidate.id] - repeat_penalty(candidate, path)
                    keep_better(states[index + 1], new_cost, (
                        value + gain, matches + len(preferences.intersection(candidate.tags)),
                        path + (candidate.id,)))
    else:
        for candidate in sorted(eligible, key=lambda dish: dish.id):
            match_score = len(preferences.intersection(candidate.tags))
            for count in range(meals, 0, -1):
                for cost, value, matches, path in flatten(states[count - 1]):
                    new_cost = cost + candidate.price_twd
                    if new_cost > budget_twd:
                        continue
                    gain = smart[candidate.id] - repeat_penalty(candidate, path)
                    keep_better(states[count], new_cost,
                                (value + gain, matches + match_score, path + (candidate.id,)))

    plans = []
    smart_total = {}
    for cost, value, score, path in flatten(states[meals]):
        smart_total[path] = round(value, 6)
        dishes = [cand_map[i] for i in path]
        has_kcal = any(d.kcal is not None for d in dishes)
        tot_kcal = sum(d.kcal for d in dishes if d.kcal is not None) if has_kcal else None
        has_prot = any(d.protein_g is not None for d in dishes)
        tot_prot = (
            round(sum(d.protein_g for d in dishes if d.protein_g is not None), 1)
            if has_prot else None
        )
        has_carb = any(d.carb_g is not None for d in dishes)
        tot_carb = (
            round(sum(d.carb_g for d in dishes if d.carb_g is not None), 1)
            if has_carb else None
        )
        has_fat = any(d.fat_g is not None for d in dishes)
        tot_fat = (
            round(sum(d.fat_g for d in dishes if d.fat_g is not None), 1)
            if has_fat else None
        )

        plans.append(
            Plan(
                dish_ids=path,
                total_twd=cost,
                preference_matches=score,
                total_kcal=tot_kcal,
                total_protein_g=tot_prot,
                total_carb_g=tot_carb,
                total_fat_g=tot_fat,
                mode=mode,
                slots=tuple(slots),
            )
        )

    if mode == "balanced":
        plans.sort(key=lambda p: (-smart_total[p.dish_ids], p.total_twd, p.dish_ids))
    elif mode == "budget":
        plans.sort(key=lambda p: (p.total_twd, -smart_total[p.dish_ids], p.dish_ids))
    elif mode == "nutrition":
        plans.sort(
            key=lambda p: (
                -(p.total_protein_g or 0.0),
                -smart_total[p.dish_ids],
                p.total_twd,
                p.dish_ids,
            )
        )
    elif mode == "calories":
        target = default_target_kcal
        plans.sort(
            key=lambda p: (
                abs((p.total_kcal or target) - target),
                -smart_total[p.dish_ids],
                p.total_twd,
                p.dish_ids,
            )
        )
    elif mode == "survival":
        plans.sort(
            key=lambda p: (
                -((p.total_kcal or 1) / max(p.total_twd, 1)),
                -smart_total[p.dish_ids],
                p.total_twd,
                p.dish_ids,
            )
        )

    if diversity:
        target = default_target_kcal
        objective = {  # the primary key each mode sorts by, as "higher is better"
            "balanced": lambda p: smart_total[p.dish_ids],
            "budget": lambda p: -p.total_twd,
            "nutrition": lambda p: p.total_protein_g or 0.0,
            "calories": lambda p: -abs((p.total_kcal or target) - target),
            "survival": lambda p: (p.total_kcal or 1) / max(p.total_twd, 1),
        }[mode]
        return diversify(plans, limit, {i: c.vendor for i, c in cand_map.items()},
                         {p.dish_ids: objective(p) for p in plans},
                         recent_dishes, daily_adjustment)
    return plans[:limit]
