"""Budget-constrained meal planning: smart shortlist + exact selection, no external libraries.

Each eligible dish gets a relevance score (nutrition fit per meal, protein, value per NT$ and the
user's taste affinity from app.modules.food.taste). Large catalogs are shortlisted by that score,
then an exact dynamic program picks distinct dishes within the budget.
"""
import math
from dataclasses import dataclass

DIETS = frozenset({"any", "vegetarian", "vegan"})
DISH_DIETS = frozenset({"omnivore", "vegetarian", "vegan"})
PREFERENCE_TAGS = frozenset({"rice", "noodles", "soup", "light", "comfort"})
MAX_CANDIDATES = 300  # shortlist size fed to the exact search
CHEAP_RESERVE = 60  # cheapest dishes always kept so a tight budget still finds a plan
NON_MEAL = frozenset({"drink", "drinks", "addon", "dessert", "snack"})  # not a meal alone
DEFAULT_MEAL_KCAL = 650
VENDOR_REPEAT_PENALTY = 0.3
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
) -> list[Plan]:
    """Multi-objective budget, calorie and nutrition constrained meal selection.

    Modes supported:
    - balanced: Maximize preference tags, minimize cost, deterministic IDs.
    - budget: Minimize total cost, maximize preference tags, deterministic IDs.
    - nutrition: Maximize protein content within budget, then preference tags and cost.
    - calories: Minimize difference to target kcal within budget, then tags and cost.
    - survival: Maximize calorie-per-TWD efficiency within tight student budget.

    Every mode uses the smart score (tag matches + relevance) as its first tie-breaker.
    With `slots` (e.g. ("breakfast", "dinner")) one dish is chosen per named meal, in that order,
    with that meal's share of the calories and slot-suited dishes preferred.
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
        ):
            eligible.append(candidate)
    if len(eligible) < meals:
        return []

    default_target_kcal = target_kcal if target_kcal is not None else DEFAULT_MEAL_KCAL * meals
    meal_kcal = default_target_kcal / meals
    smart = {
        c.id: len(preferences.intersection(c.tags)) + relevance(c, mode, meal_kcal)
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

    def keep_better(table, cost, state):
        old = table.get(cost)
        if old is None:
            table[cost] = state
            return
        new_val, old_val = state_score(state[0], state[2]), state_score(old[0], old[2])
        if new_val > old_val or (new_val == old_val and state[2] < old[2]):
            table[cost] = state

    def repeat_penalty(candidate, path):
        if candidate.vendor and any(cand_map[i].vendor == candidate.vendor for i in path):
            return VENDOR_REPEAT_PENALTY  # variety across the day's meals
        return 0.0

    # Per meal count: total cost -> (smart value, tag matches, dish ids); exact over the shortlist.
    states: list[dict[int, tuple[float, int, tuple[int, ...]]]] = [
        {} for _ in range(meals + 1)
    ]
    states[0][0] = (0.0, 0, ())
    if slots:
        share = sum(SLOT_KCAL_SHARE[slot] for slot in slots)
        for index, slot in enumerate(slots):
            slot_kcal = default_target_kcal * SLOT_KCAL_SHARE[slot] / share
            scores = {c.id: len(preferences.intersection(c.tags)) + relevance(c, mode, slot_kcal)
                      + slot_fit(c, slot) for c in eligible}
            pool = shortlist(eligible, scores, SLOT_CANDIDATES)
            for cost, (value, matches, path) in states[index].items():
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
                for cost, (value, matches, path) in list(states[count - 1].items()):
                    new_cost = cost + candidate.price_twd
                    if new_cost > budget_twd:
                        continue
                    gain = smart[candidate.id] - repeat_penalty(candidate, path)
                    keep_better(states[count], new_cost,
                                (value + gain, matches + match_score, path + (candidate.id,)))

    plans = []
    smart_total = {}
    for cost, (value, score, path) in states[meals].items():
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

    return plans[:limit]
