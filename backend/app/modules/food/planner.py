"""Exact budget-constrained selection of distinct dishes, without external libraries."""
from dataclasses import dataclass

DIETS = frozenset({"any", "vegetarian", "vegan"})
DISH_DIETS = frozenset({"omnivore", "vegetarian", "vegan"})
PREFERENCE_TAGS = frozenset({"rice", "noodles", "soup", "light", "comfort"})
MAX_CANDIDATES = 300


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


def matches_diet(dish_diet: str, requested: str) -> bool:
    if requested not in DIETS or dish_diet not in DISH_DIETS:
        raise ValueError("Unsupported dietary filter")
    return (
        requested == "any"
        or dish_diet == requested
        or requested == "vegetarian" and dish_diet == "vegan"
    )


def recommend(
    candidates: list[Candidate],
    budget_twd: int,
    meals: int = 1,
    diet: str = "any",
    preferred_tags: tuple[str, ...] = (),
    limit: int = 3,
    mode: str = "balanced",
    target_kcal: int | None = None,
) -> list[Plan]:
    """Multi-objective budget, calorie and nutrition constrained meal selection.

    Modes supported:
    - balanced: Maximize preference tags, minimize cost, deterministic IDs.
    - budget: Minimize total cost, maximize preference tags, deterministic IDs.
    - nutrition: Maximize protein content within budget, then preference tags and cost.
    - calories: Minimize difference to target kcal within budget, then tags and cost.
    - survival: Maximize calorie-per-TWD efficiency within tight student budget.
    """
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
        ):
            eligible.append(candidate)
    if len(eligible) > MAX_CANDIDATES:
        raise ValueError("Too many eligible dishes; narrow the canteen or dietary filter")
    if len(eligible) < meals:
        return []

    cand_map = {c.id: c for c in eligible}
    default_target_kcal = target_kcal if target_kcal is not None else 650 * meals

    def state_score(score: int, path: tuple[int, ...]) -> tuple:
        if mode == "balanced":
            return (score,)
        elif mode == "budget":
            return (score,)
        elif mode == "nutrition":
            prot = sum(cand_map[i].protein_g or 0.0 for i in path)
            return (round(prot, 1), score)
        elif mode == "calories":
            tot_kcal = sum(cand_map[i].kcal or 0 for i in path)
            return (-abs(tot_kcal - default_target_kcal), score)
        elif mode == "survival":
            tot_kcal = sum(cand_map[i].kcal or 0 for i in path)
            cost = sum(cand_map[i].price_twd for i in path)
            eff = tot_kcal / max(cost, 1)
            return (eff, score)
        return (score,)

    states: list[dict[int, tuple[int, tuple[int, ...]]]] = [
        {} for _ in range(meals + 1)
    ]
    states[0][0] = (0, ())
    for candidate in sorted(eligible, key=lambda dish: dish.id):
        match_score = len(preferences.intersection(candidate.tags))
        for count in range(meals, 0, -1):
            for cost, (score, path) in list(states[count - 1].items()):
                new_cost = cost + candidate.price_twd
                if new_cost > budget_twd:
                    continue
                new_path = path + (candidate.id,)
                new_state = (score + match_score, new_path)
                old = states[count].get(new_cost)
                if old is None:
                    states[count][new_cost] = new_state
                else:
                    new_val = state_score(new_state[0], new_state[1])
                    old_val = state_score(old[0], old[1])
                    if new_val > old_val or (new_val == old_val and new_path < old[1]):
                        states[count][new_cost] = new_state

    plans = []
    for cost, (score, path) in states[meals].items():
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
            )
        )

    if mode == "balanced":
        plans.sort(key=lambda p: (-p.preference_matches, p.total_twd, p.dish_ids))
    elif mode == "budget":
        plans.sort(key=lambda p: (p.total_twd, -p.preference_matches, p.dish_ids))
    elif mode == "nutrition":
        plans.sort(
            key=lambda p: (
                -(p.total_protein_g or 0.0),
                -p.preference_matches,
                p.total_twd,
                p.dish_ids,
            )
        )
    elif mode == "calories":
        target = default_target_kcal
        plans.sort(
            key=lambda p: (
                abs((p.total_kcal or target) - target),
                -p.preference_matches,
                p.total_twd,
                p.dish_ids,
            )
        )
    elif mode == "survival":
        plans.sort(
            key=lambda p: (-((p.total_kcal or 1) / max(p.total_twd, 1)), p.total_twd, p.dish_ids)
        )

    return plans[:limit]
