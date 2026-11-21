# BRIEF-PLANNER-FIX-01 — Planner modes all return the same cheap plans

**Task:** PLANNER (leader report 2026-11-21: "sorting in the plan keeps suggesting cheap dishes no matter what I change"). Branch `feature/demo-polish`. **Owner:** Sonnet implementer.

## Diagnosis (lead, measured on the running pitch DB via `POST /api/v1/food/planner`, slots lunch+dinner)
| Budget | balanced / nutrition / calories | budget / survival |
|---|---|---|
| 200 and 400 | identical: 130 (55+75), 135, 140 | identical: 15 (7+8), 18, 19 NT$ |

Three causes:
1. **The non-meal filter never runs.**
   - `planner.py:167` drops `candidate.category in NON_MEAL`, but the router builds `Candidate`s without `category` (check `Candidate(` in `backend/app/modules/food/router.py`), so it is always `None`.
   - The category lives in the dish description: `bibi_rank.category_of(dish)` = `field_of(dish.description, "Category")`.
   - As a result add-ons and upgrades are planned as meals. Examples priced 5 NT$: "[Sandwich Express] Thick Slice Upgrade", "Noodle Substitution Upgrade", "Taro Balls Add-on".
   - `slot_fit` (planner.py:67) also never gets a category.
2. **The pitch DB has no nutrition.**
   - `backend/data/pitch.db` has 1064 dishes but 0 `dish_nutritions` rows (`bite.db` has 1064).
   - Every kcal/protein value is neutral, so nutrition, calories and balanced collapse into the same ranking.
   - `scripts/pitch.sh reset` imports catalogs but no nutrition. The nutrition CSVs are not in the repo; the data exists only in the local `bite.db`.
3. **Budget/survival have no meal floor.** Even with categories, sorting by lowest total can still pick a tiny side. A planned lunch or dinner must be a real meal.

## Acceptance
1. Router passes `category=category_of(dish)` (and anything else `Candidate` expects but never gets) into the planner. Add-ons, upgrades, drinks, desserts and snacks never appear as a meal.
   - Also exclude dishes whose **name** marks them as an extra: "Add-on", "Upgrade", "Substitution", "Extra", "加", "加購"; follow the patterns `bibi_rank.EXTRA_WORDS` already uses where possible.
2. **Meal floor.** With known kcal: lunch/dinner ≥ 300 kcal, breakfast ≥ 200 kcal, unslotted meal ≥ 250 kcal. With unknown kcal: price ≥ 30 NT$ for lunch/dinner. Put the constants in `planner.py`.
3. **Modes visibly differ** on the same request (unit test with a small fixture catalog):
   - budget → the cheapest valid meals;
   - nutrition → the highest protein within budget;
   - calories → closest to the target kcal;
   - survival → best kcal per NT$;
   - balanced → a mix.
   - Assert that the top plans of at least 3 modes are different.
4. **Balanced uses the budget sensibly.** Add a small preference for plans that use 60–100% of the budget, so raising the budget from 200 to 400 can change balanced's pick when better dishes become affordable. Keep it a weight in `WEIGHTS`/scoring; tests for both budgets.
5. **Pitch nutrition.** `scripts/pitch.sh reset` copies `dish_nutritions` from `backend/data/bite.db` into `pitch.db`, opening `bite.db` **read-only** (`file:...?mode=ro`, URI) and only for matching dish ids. If `bite.db` is missing, print a clear warning and continue. Also add a `pitch.sh nutrition` subcommand that does only this step, so the current pitch DB can be fixed without a reset.
6. No API or schema change; the response shape is unchanged.

## Allowed files
- `backend/app/modules/food/planner.py`, `backend/app/modules/food/router.py` (Candidate construction only)
- `backend/tests/test_planner*.py` (find the existing planner tests; extend them)
- `scripts/pitch.sh`
- `docs/handoffs/PLANNER-FIX-01.md` (new)

## Checks
- `.venv/bin/python -m pytest -q backend/tests` (report counts)
- `scripts/pitch.sh nutrition` on the existing `pitch.db` (the pitch backend is running for the leader; the copy is a plain SQLite insert and is safe while it runs; do not restart it). Then repeat the lead's measurement against `http://127.0.0.1:8000/api/v1/food/planner` with a demo account from `.local/demo-accounts.json` (never print passwords). Paste the before/after table for all 5 modes × budgets 200/400 into the handoff. **Note:** the running server will not pick up the Python planner change until restarted. Measure the planner change with a unit test or an in-process call, and say so.

## Stop if
- Category data is missing for most dishes (then report coverage numbers).

## Handoff
`docs/handoffs/PLANNER-FIX-01.md`. Do not commit.
