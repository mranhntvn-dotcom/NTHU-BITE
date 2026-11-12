# PLANNER-SMART Handoff — personalised, catalog-size-independent planner

**Owner:** leader session (Claude Code), direct leader assignment (no GitHub Issue)
**Branch:** `sprint/2026-11-12`; no PR or push
**Date:** 2026-11-12
**Status:** Ready for Review

## Why

With the real catalog (1,064 dishes) every unfiltered plan failed with
"Too many eligible dishes; narrow the canteen or dietary filter" (hard 300-candidate cap).

## What changed (Python only, no new dependency, no API/schema change)

- `backend/app/modules/food/planner.py`
  - `relevance()`: per-dish score from calorie fit per meal (Gaussian around target/meals),
    protein, kcal per NT$ and taste affinity; weights per mode in `WEIGHTS`. Unknown nutrition
    is neutral, so old small-catalog behaviour (and the exhaustive-oracle test) is unchanged.
  - `shortlist()`: above 300 eligible dishes keep the best 240 by score plus the 60 cheapest,
    then the existing exact dynamic program runs. Real catalog: < 0.1 s per request.
  - Drinks, add-ons, desserts and snacks are not planned as meals; a repeated stall inside one
    plan costs 0.3 so a day's meals vary. Every mode uses the smart score as first tie-breaker.
- `backend/app/modules/food/taste.py` (new): content-based taste model. Dish feature vector
  (stall, category, cuisine, tags, price band, macro profile); user vector = recency-weighted
  (14-day half-life) sum of their own meal logs + favorites; affinity = cosine similarity,
  +0.35 for want-to-try stalls, -0.6 for dishes eaten in the last two days. `reasons()` builds
  the "Why: ..." text (often eat at X / something new / want-to-try / N different stalls).
- `backend/app/modules/food/router.py`: `/food/planner` loads the caller's profile (own data only),
  passes category/stall/affinity, appends reasons; drops the 422 cap.
- `docs/API.md`: planner section updated.

## Tests actually run

- `tests/test_planner.py` (cap test replaced by: 1,200-dish shortlist under 5 s, tight-budget
  cheap reserve, non-meal categories, affinity + variety), `tests/test_taste.py` (new: parsers,
  recency/affinity/reasons, neutral new user, endpoint personalisation).
- Planner/food/daily-plan/MVP-journey/media-policy suites: 57 passed. Full backend suite: 611 passed, 1 failed (pre-existing `test_anti_cheat_fourth_self_reported_meal_gives_no_xp`).
- Manual: real DB, 5 modes, all 200 in 0.01–0.07 s.

## Risks / follow-up

- Survival mode still prefers the cheapest calories (e.g. two toasts); that is its contract.
- Taste needs logged meals; new users get nutrition/value ranking only.

## Follow-up (same day): named meals, option layout, meal logging

- Planner request takes optional `slots` (breakfast/lunch/dinner); one dish per slot with the
  slot's calorie share and slot-suited categories; options return `meal_slots`. The Plan sheet
  asks "Which meals?" (Breakfast/Lunch/Dinner toggles) instead of 1/2/3 meals.
- Plan options are a wrapping card list instead of a horizontal scroller (mouse users could not
  reach options 2–3).
- "Log a meal" offers two ways (`MealFinder`): canteen -> stall (storefront photo) -> dish, with an
  "All dishes at this canteen" fallback; or BITE Vision (photo -> top-3 -> confirm). Vision has no
  trained model yet, so the server answers 503 and the sheet says so and offers the canteen path.
- New `GET /food/dishes/{id}`. `e2e/club.mjs` updated to the new logging flow (not run).
