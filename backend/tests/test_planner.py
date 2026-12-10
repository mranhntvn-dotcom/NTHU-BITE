import itertools
import random
import time
import unittest

from app.modules.food.planner import Candidate, matches_diet, recommend


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.dishes = [
            Candidate(1, 60, "vegan", ("rice",)),
            Candidate(2, 80, "vegetarian", ("noodles",)),
            Candidate(3, 100, "omnivore", ("rice", "comfort")),
            Candidate(4, 50, "vegan", ("soup",), available=False),
        ]

    def test_exact_budget_boundary_and_distinct_meals(self):
        result = recommend(self.dishes, 140, meals=2)
        self.assertEqual(result[0].dish_ids, (1, 2))
        self.assertEqual(result[0].total_twd, 140)
        self.assertEqual(recommend(self.dishes, 139, meals=2), [])

    def test_no_match_and_empty_catalog(self):
        self.assertEqual(recommend([], 100), [])
        self.assertEqual(recommend(self.dishes, 59), [])
        self.assertEqual(recommend(self.dishes, 300, meals=2, diet="vegan"), [])

    def test_hard_diet_filters(self):
        vegetarian = recommend(self.dishes, 300, meals=2, diet="vegetarian")
        self.assertEqual(vegetarian[0].dish_ids, (1, 2))
        vegan = recommend(self.dishes, 300, diet="vegan")
        self.assertEqual(vegan[0].dish_ids, (1,))
        self.assertTrue(matches_diet("vegan", "vegetarian"))
        self.assertFalse(matches_diet("omnivore", "vegetarian"))

    def test_preferences_rank_before_cost_without_breaking_budget(self):
        preferred = recommend(self.dishes, 100, preferred_tags=("comfort",))
        self.assertEqual(preferred[0].dish_ids, (3,))

    def test_balanced_rotates_away_from_recent_meals_without_excluding_them(self):
        dishes = [Candidate(1, 60, "vegan", affinity=0.9), Candidate(2, 70, "vegan")]
        self.assertEqual(recommend(dishes, 70, slots=("lunch",))[0].dish_ids, (1,))
        fresh = recommend(dishes, 70, slots=("lunch",), recent_dishes={1})
        self.assertEqual(fresh[0].dish_ids, (2,))
        tight = recommend(dishes, 60, slots=("lunch",), recent_dishes={1})
        self.assertEqual(tight[0].dish_ids, (1,))

    def test_daily_rotation_is_stable_and_varies_equivalent_dishes(self):
        dishes = [Candidate(i, 60, "vegan") for i in range(1, 13)]
        seed = "student:2026-12-10"
        today = recommend(dishes, 60, rotation_seed=seed, diversity=True)
        self.assertEqual(today, recommend(dishes, 60, rotation_seed=seed, diversity=True))
        first_choices = {
            recommend(dishes, 60, rotation_seed=f"student:2026-12-{day}")[0].dish_ids
            for day in range(10, 16)
        }
        self.assertGreater(len(first_choices), 1)

    def test_budget_stays_cheapest_and_prefers_fresh_alternatives_at_equal_cost(self):
        dishes = [Candidate(1, 60, "vegan"), Candidate(2, 65, "vegan"),
                  Candidate(3, 65, "vegan"), Candidate(4, 55, "omnivore")]
        plans = recommend(dishes, 65, diet="vegan", mode="budget", limit=2,
                          diversity=True, recent_dishes={1, 2})
        self.assertEqual([p.dish_ids for p in plans], [(1,), (3,)])
        under_budget = recommend(self.dishes, 99, preferred_tags=("comfort",))
        self.assertEqual(under_budget[0].dish_ids, (1,))

    def test_no_dish_repetition(self):
        single = [Candidate(1, 60, "vegan")]
        self.assertEqual(recommend(single, 180, meals=3), [])

    def test_deterministic_ties_and_duplicate_preference_tags(self):
        dishes = [Candidate(9, 60, "vegan", ("rice",)), Candidate(2, 60, "vegan", ("rice",))]
        result = recommend(dishes, 60, preferred_tags=("rice", "rice"))
        self.assertEqual(result[0].dish_ids, (2,))
        self.assertEqual(result[0].preference_matches, 1)
        self.assertEqual(result, recommend(list(reversed(dishes)), 60, preferred_tags=("rice",)))

    def test_at_most_three_alternatives_with_valid_totals(self):
        result = recommend(self.dishes, 300)
        self.assertEqual(len(result), 3)
        prices = {dish.id: dish.price_twd for dish in self.dishes}
        for plan in result:
            self.assertEqual(plan.total_twd, sum(prices[i] for i in plan.dish_ids))
            self.assertLessEqual(plan.total_twd, 300)

    def test_invalid_request_bounds_and_tags(self):
        invalid = [
            {"budget_twd": 0}, {"budget_twd": 3001}, {"budget_twd": 100.5},
            {"budget_twd": True}, {"budget_twd": 100, "meals": 0},
            {"budget_twd": 100, "meals": 4}, {"budget_twd": 100, "meals": True},
            {"budget_twd": 100, "diet": "unsupported"},
            {"budget_twd": 100, "preferred_tags": ("fabricated-nutrition",)},
            {"budget_twd": 100, "limit": 0},
        ]
        for request in invalid:
            with self.subTest(request=request), self.assertRaises(ValueError):
                recommend(self.dishes, **request)

    def test_bad_catalog_records_rejected(self):
        invalid = [
            [Candidate(1, 0, "vegan")], [Candidate(1, 50.5, "vegan")],
            [Candidate(1, True, "vegan")], [Candidate(0, 50, "vegan")],
            [Candidate(1, 50, "unknown")],
            [Candidate(1, 60, "vegan"), Candidate(1, 80, "vegan")],
        ]
        for dishes in invalid:
            with self.subTest(dishes=dishes), self.assertRaises(ValueError):
                recommend(dishes, 100)

    def test_large_catalog_is_shortlisted_not_refused(self):
        dishes = [Candidate(i, 20 + i % 200, "vegan", kcal=300 + i % 700, protein_g=10 + i % 40)
                  for i in range(1, 1201)]
        start = time.perf_counter()
        plans = recommend(dishes, 300, meals=3)
        self.assertLess(time.perf_counter() - start, 5)
        self.assertEqual(len(plans), 3)
        self.assertTrue(all(p.total_twd <= 300 and len(set(p.dish_ids)) == 3 for p in plans))

    def test_tight_budget_still_planned_from_cheap_reserve(self):
        dishes = [Candidate(i, 200, "vegan", kcal=650, protein_g=40) for i in range(1, 900)]
        dishes.append(Candidate(5000, 30, "vegan", kcal=300, protein_g=2))
        self.assertEqual(recommend(dishes, 40)[0].dish_ids, (5000,))

    def test_drinks_and_addons_are_not_meals(self):
        dishes = [Candidate(1, 30, "vegan", category="drinks", kcal=900),
                  Candidate(2, 35, "vegan", category="addon", kcal=900),
                  Candidate(3, 80, "vegan", category="rice", kcal=600)]
        self.assertEqual([p.dish_ids for p in recommend(dishes, 200)], [(3,)])

    def test_taste_affinity_and_variety_steer_balanced_plans(self):
        dishes = [Candidate(1, 80, "omnivore", kcal=650, protein_g=30, vendor="A"),
                  Candidate(2, 80, "omnivore", kcal=650, protein_g=30, vendor="A"),
                  Candidate(3, 80, "omnivore", kcal=650, protein_g=30, vendor="B", affinity=1.0)]
        self.assertEqual(recommend(dishes, 80)[0].dish_ids, (3,))
        self.assertEqual(recommend(dishes, 160, meals=2)[0].dish_ids, (1, 3))

    def test_maximum_budget_and_meal_bounds(self):
        dishes = [Candidate(i, 1000, "vegan") for i in range(1, 4)]
        self.assertEqual(recommend(dishes, 3000, meals=3)[0].total_twd, 3000)
        self.assertEqual(recommend(dishes, 2999, meals=3), [])

    def test_random_catalogs_match_exhaustive_search_oracle(self):
        rng = random.Random(42)
        for _ in range(100):
            dishes = [
                Candidate(
                    i, rng.randint(1, 20), rng.choice(("vegan", "vegetarian", "omnivore")),
                    (rng.choice(("rice", "noodles", "soup")),),
                    available=rng.choice((True, True, False)),
                )
                for i in range(1, 9)
            ]
            budget = rng.randint(1, 60)
            meals = rng.randint(1, 3)
            diet = rng.choice(("any", "vegan", "vegetarian"))
            preferences = ("rice", "noodles")
            possible = []
            for combo in itertools.combinations(dishes, meals):
                cost = sum(d.price_twd for d in combo)
                if cost <= budget and all(
                    d.available and matches_diet(d.diet, diet) for d in combo
                ):
                    score = sum(len(set(d.tags).intersection(preferences)) for d in combo)
                    possible.append((-score, cost, tuple(d.id for d in combo)))
            possible.sort()
            unique_costs = []
            seen = set()
            for entry in possible:
                if entry[1] not in seen:
                    seen.add(entry[1])
                    unique_costs.append(entry)
            expected = unique_costs[:3]
            actual = recommend(dishes, budget, meals, diet, preferences)
            self.assertEqual(
                [(-p.preference_matches, p.total_twd, p.dish_ids) for p in actual], expected
            )

    def test_named_slots_pick_slot_suited_dishes_in_order(self):
        dishes = [Candidate(1, 40, "vegan", category="toast", kcal=450, protein_g=12, vendor="A"),
                  Candidate(2, 90, "vegan", category="rice", kcal=700, protein_g=30, vendor="B"),
                  Candidate(3, 85, "vegan", category="noodles", kcal=650, protein_g=28, vendor="C")]
        plan = recommend(dishes, 200, slots=("breakfast", "dinner"))[0]
        self.assertEqual(plan.slots, ("breakfast", "dinner"))
        self.assertEqual(plan.dish_ids[0], 1)  # toast for breakfast, a main for dinner
        self.assertIn(plan.dish_ids[1], (2, 3))
        self.assertEqual(recommend(dishes, 200, slots=("dinner",))[0].dish_ids[0] in (2, 3), True)

    def test_slot_validation_and_budget(self):
        dishes = [Candidate(i, 50, "vegan", category="rice", kcal=600) for i in range(1, 5)]
        with self.assertRaises(ValueError):
            recommend(dishes, 200, slots=("lunch", "lunch"))
        with self.assertRaises(ValueError):
            recommend(dishes, 200, slots=("brunch",))
        self.assertEqual(recommend(dishes, 99, slots=("lunch", "dinner")), [])
        plans = recommend(dishes, 150, slots=("breakfast", "lunch", "dinner"))
        self.assertTrue(plans and len(set(plans[0].dish_ids)) == 3)


if __name__ == "__main__":
    unittest.main()


class PlannerModeTests(unittest.TestCase):
    # (id, price, kcal, protein, name, category)
    ROWS = [
        (1, 55, 450, 12, "Cheap rice", "rice"), (2, 70, 600, 20, "Chicken rice", "rice"),
        (3, 95, 700, 40, "Protein bowl", "combo"), (4, 120, 520, 30, "Steak noodles", "noodles"),
        (5, 150, 900, 35, "Big combo", "combo"), (6, 85, 1000, 18, "Fried rice XL", "rice"),
        (7, 5, 100, 1, "Thick Slice Upgrade", "rice"), (8, 8, 90, 2, "Taro Add-on", "addon"),
        (9, 40, 250, 8, "Milk tea", "drink"), (10, 20, 200, 3, "Small side", "rice"),
    ]

    def catalog(self):
        return [Candidate(i, p, "omnivore", (), True, k, pr, None, None, c, None, 0.0, n)
                for i, p, k, pr, n, c in self.ROWS]

    def plan(self, mode, budget=300, **kw):
        return recommend(self.catalog(), budget, slots=("lunch", "dinner"), mode=mode,
                         target_kcal=1300, **kw)[0]

    def test_extras_and_sides_never_planned(self):
        for mode in ("budget", "survival", "balanced", "nutrition", "calories"):
            self.assertFalse({7, 8, 9, 10} & set(self.plan(mode).dish_ids), mode)

    def test_modes_differ(self):
        picks = {m: self.plan(m).dish_ids for m in ("budget", "nutrition", "calories", "survival", "balanced")}
        self.assertEqual(set(picks["budget"]), {1, 2})
        self.assertEqual(set(picks["nutrition"]), {3, 5})
        self.assertGreaterEqual(len(set(picks.values())), 3)

    def test_unknown_kcal_needs_meal_price(self):
        rows = [Candidate(1, 10, "omnivore"), Candidate(2, 50, "omnivore"), Candidate(3, 60, "omnivore")]
        self.assertEqual(recommend(rows, 200, slots=("lunch", "dinner"))[0].dish_ids, (2, 3))
