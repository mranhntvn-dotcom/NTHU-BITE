"""Explainable reciprocal meal compatibility, with diversity rather than popularity.

No image analysis, private messages, incoming Likes or protected demographic
attributes are scoring signals. Gender/age belong to eligibility, not ranking.
Scores are ordering heuristics, not probabilities of romantic compatibility.
"""

from collections import Counter
from math import log, sqrt

LEVELS = {"dish_ids": 5.0, "shop_ids": 3.0, "tags": 1.5, "canteen_ids": 0.75}
VERSION = "meal-reciprocal-v1"


def food_vector(preferences, catalog):
    selected = set(preferences.get("dish_ids", []))
    inferred = {tag for d in catalog["dishes"] if d["id"] in selected for tag in d["tags"]}
    return {
        (level, str(value))
        for level in LEVELS
        for value in set(preferences.get(level, [])) | (inferred if level == "tags" else set())
    }


def reciprocal_food(first, second, frequencies, population):
    def weight(token):
        # Bounded IDF reduces the influence of universally selected food tags.
        return LEVELS[token[0]] * min(2.5, 1 + log((population + 1) / (frequencies[token] + 1)))

    common = first & second
    overlap = sum(weight(token) for token in common)
    a, b = sum(map(weight, first)), sum(map(weight, second))
    # Harmonic mean of each person's preference coverage penalizes selecting
    # every catalog item just to overlap with everyone.
    reciprocal = 2 * overlap / (a + b) if a + b else 0
    evidence = sum(1 for token in common if token[0] in ("dish_ids", "shop_ids"))
    confidence = (len(common) + evidence) / (len(common) + evidence + 4)
    # Sparse profiles shrink toward a neutral prior, never a perfect score.
    return confidence * reciprocal + (1 - confidence) * 0.25


def interval_overlap(first, second):
    low, high = max(first[0], second[0]), min(first[1], second[1])
    if low > high:
        return 0.0
    union = max(first[1], second[1]) - min(first[0], second[0])
    return (high - low) / union if union else 1.0


def compatibility(first, second, first_settings, second_settings, frequencies, population):
    signals = [(0.55, reciprocal_food(first, second, frequencies, population))]
    a, b = set(first_settings["meal_slots"]), set(second_settings["meal_slots"])
    if a and b:
        signals.append((0.20, 2 * len(a & b) / (len(a) + len(b))))
    a_budget, b_budget = first_settings["budget"], second_settings["budget"]
    if a_budget and b_budget:
        signals.append((0.15, interval_overlap(a_budget, b_budget)))
    a_intent, b_intent = first_settings["intent"], second_settings["intent"]
    if a_intent != "open" and b_intent != "open":
        signals.append((0.10, float(a_intent == b_intent)))
    # Renormalize only jointly known signals; missing data is not a mismatch.
    return sum(w * score for w, score in signals) / sum(w for w, _ in signals)


def diverse_order(viewer, candidates, catalog):
    """MMR reranking with stronger diversity emphasis every fifth card.

    candidates: (user_id, preferences, discovery settings). Stable IDs settle
    ties; pagination snapshots the result, so repeated page reads cannot reorder.
    """
    if not candidates:
        return []
    vectors = {identifier: food_vector(p, catalog) for identifier, p, _ in candidates}
    own = food_vector(viewer[0], catalog)
    frequency = Counter(token for vector in vectors.values() for token in vector)
    frequency.update(own)
    scores = {
        identifier: compatibility(
            own, vectors[identifier], viewer[1], settings, frequency, len(candidates) + 1
        )
        for identifier, _, settings in candidates
    }
    remaining = set(vectors)
    chosen = []
    while remaining:

        def priority(identifier):
            vector = vectors[identifier]
            redundancy = max(
                (
                    len(vector & vectors[other]) / sqrt(max(1, len(vector) * len(vectors[other])))
                    for other in chosen[-4:]
                ),
                default=0,
            )
            diversity = 0.20 if len(chosen) % 5 == 4 else 0.08
            return (scores[identifier] - diversity * redundancy, identifier)

        best = max(remaining, key=priority)
        chosen.append(best)
        remaining.remove(best)
    return chosen
