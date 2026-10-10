"""Exact budget-constrained selection of distinct dishes, without external libraries."""
from dataclasses import dataclass

DIETS = frozenset({"any", "vegetarian", "vegan"})
DISH_DIETS = frozenset({"omnivore", "vegetarian", "vegan"})
PREFERENCE_TAGS = frozenset({"rice", "noodles", "soup", "light", "comfort"})
MAX_CANDIDATES = 300


@dataclass(frozen=True)
class Candidate:
    id: int
    price_twd: int
    diet: str
    tags: tuple[str, ...] = ()
    available: bool = True


@dataclass(frozen=True)
class Plan:
    dish_ids: tuple[int, ...]
    total_twd: int
    preference_matches: int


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
) -> list[Plan]:
    """Maximize tag matches, then minimize cost, then sort IDs deterministically.

    Dynamic programming retains the best combination for each (meal count, cost).
    This is exact for the additive tag objective. Alternatives have distinct
    total costs; combinations tied on cost and score choose lexicographic IDs.
    O(N * meals * budget) bounded work; no repeated dishes or fractional money.
    """
    if type(budget_twd) is not int or not 1 <= budget_twd <= 3000:
        raise ValueError("Total budget must be a whole TWD amount from 1 to 3000")
    if type(meals) is not int or not 1 <= meals <= 3:
        raise ValueError("Choose 1 to 3 meals")
    if diet not in DIETS:
        raise ValueError("Unsupported dietary filter")
    if type(limit) is not int or not 1 <= limit <= 3:
        raise ValueError("Choose 1 to 3 alternatives")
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

    states: list[dict[int, tuple[int, tuple[int, ...]]]] = [
        {} for _ in range(meals + 1)
    ]
    states[0][0] = (0, ())
    for candidate in sorted(eligible, key=lambda dish: dish.id):
        match_score = len(preferences.intersection(candidate.tags))
        for count in range(meals, 0, -1):
            for cost, (score, path) in states[count - 1].items():
                new_cost = cost + candidate.price_twd
                if new_cost > budget_twd:
                    continue
                new_state = (score + match_score, path + (candidate.id,))
                old = states[count].get(new_cost)
                if old is None or new_state[0] > old[0] or (
                    new_state[0] == old[0] and new_state[1] < old[1]
                ):
                    states[count][new_cost] = new_state

    ranked = [
        Plan(dish_ids=path, total_twd=cost, preference_matches=score)
        for cost, (score, path) in states[meals].items()
    ]
    ranked.sort(key=lambda plan: (-plan.preference_matches, plan.total_twd, plan.dish_ids))
    return ranked[:limit]
