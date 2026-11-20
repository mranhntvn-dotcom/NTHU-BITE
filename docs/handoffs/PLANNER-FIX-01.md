# PLANNER-FIX-01 handoff

## Done
- `planner.py`: `Candidate.name` (new, last field, default ""), `EXTRA_NAME` regex (add-on, upgrade, substitution, extra, 加購/加料/加) excludes extras by name; meal floor (`MIN_MEAL_KCAL` breakfast 200 / lunch+dinner 300 / unslotted 250; unknown kcal: price >= 30 for lunch/dinner) via `is_meal()`, applied to unslotted eligibility and per-slot pools.
- `router.py`: passes `d.name` into `Candidate`. Category was ALREADY passed (`field_of(d.description, "Category")`), so the brief's cause 1 about category was wrong; the real leak was upgrades/substitutions carrying category rice/combo, now caught by name.
- `scripts/pitch.sh`: `nutrition` subcommand + `reset` calls it; bite.db opened `mode=ro`, only matching dish ids, warning if unreadable.
- Scoring, WEIGHTS, relevance(), mode sorts unchanged (item 4 dropped per lead).
- Tests: `test_planner.py` new `PlannerModeTests` (extras never planned, >=3 distinct mode picks, unknown-kcal price floor); `test_tight_budget...` fixture kcal 200->300 (floor); `test_daily_plans.py` (outside allowed list, 1 value) dish 101 kcal 220->260 so it stays above the 250 floor.

## Measurements (lunch+dinner, demo account, never printed password)
Before (pitch.db without nutrition, old server):
| mode | 200 | 400 |
|---|---|---|
| balanced | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch |
| nutrition | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch |
| calories | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch | 165 NT$ None kcal: [Haofu Curry] Satay Beef Ric + [You Ji Fast Food] Crispy Ch |
| survival | 15 NT$ None kcal: [Four Seas Dragon] Cabbage F + [Four Seas Dragon] Vegetable | 15 NT$ None kcal: [Four Seas Dragon] Cabbage F + [Four Seas Dragon] Vegetable |
| budget | 15 NT$ None kcal: [Four Seas Dragon] Cabbage F + [Four Seas Dragon] Vegetable | 15 NT$ None kcal: [Four Seas Dragon] Cabbage F + [Four Seas Dragon] Vegetable |

After `scripts/pitch.sh nutrition` (1064 rows), OLD server code still running:
| mode | 200 | 400 |
|---|---|---|
| balanced | 165 NT$ 1341 kcal: [You Ji Fast Food] Crispy Ch + [Braised Ruyi Fang] Oil-Poac | 165 NT$ 1341 kcal: [You Ji Fast Food] Crispy Ch + [Braised Ruyi Fang] Oil-Poac |
| nutrition | 190 NT$ 1485 kcal: [Miss Charcoal Grill] Charco + [Miss Charcoal Grill] Grille | 190 NT$ 1485 kcal: [Miss Charcoal Grill] Charco + [Miss Charcoal Grill] Grille |
| calories | 130 NT$ 1300 kcal: [You Ji Fast Food] Crispy Ch + [Yi Chuan Xiang] Fried Rice  | 205 NT$ 1300 kcal: [You Ji Fast Food] Crispy Ch + [Tong Shi Corner] Sesame Sau |
| survival | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To |
| budget | 15 NT$ 92 kcal: [Four Seas Dragon] Vegetable + [Four Seas Dragon] Cabbage F | 15 NT$ 92 kcal: [Four Seas Dragon] Vegetable + [Four Seas Dragon] Cabbage F |

After, NEW planner code in-process against pitch.db (read-only), original scoring:
| mode | 200 | 400 |
|---|---|---|
| balanced | 165 NT$ 1341 kcal: [You Ji Fast Food] Crispy Ch + [Braised Ruyi Fang] Oil-Poac | 165 NT$ 1341 kcal: [You Ji Fast Food] Crispy Ch + [Braised Ruyi Fang] Oil-Poac |
| nutrition | 190 NT$ 1485 kcal: [Miss Charcoal Grill] Charco + [Miss Charcoal Grill] Grille | 190 NT$ 1485 kcal: [Miss Charcoal Grill] Charco + [Miss Charcoal Grill] Grille |
| calories | 155 NT$ 1295 kcal: [You Ji Fast Food] Crispy Ch + [You Ji Fast Food] Tenderloi | 205 NT$ 1300 kcal: [You Ji Fast Food] Crispy Ch + [Tong Shi Corner] Sesame Sau |
| survival | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To |
| budget | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To | 40 NT$ 610 kcal: [Sandwich Express] Chocolate + [Sandwich Express] Peanut To |


Note: running server not restarted; it needs a restart to pick up the Python change. Balanced is identical for 200 and 400 (original scoring, no budget-use term); nutrition identical too. Budget and survival now both pick the same 40 NT$ plan (610 kcal) at both budgets; they tie. Reported, not re-tuned.

## Checks
EOF_T
- `pytest -q backend/tests`: 760 passed, 2 failed.
  - `test_mvp_gate_journey_complete_flow`: caused by this change. Its planner call (150 NT$, 2 meals) needs dish 4 (130 kcal, a side), which the 250 kcal meal floor now excludes, so there are no options. Not edited (test outside the allowed list). Needs a fixture change by the lead, e.g. dish 4 kcal >= 250 (the later `total_kcal == 850` assert would change too).
  - `test_progression.py::test_shop_retries_and_non_sale`: unrelated, progression files are modified in the dirty tree. Not investigated.
- `tests/test_planner.py` + `tests/test_daily_plans.py`: 32 passed.
- Not run: manual UI; the running server was not restarted.

## Lead follow-up (2026-11-21): hybrid recommender upgrade, done by the lead at the leader's request
- **Fixes:** `EXTRA_NAME` narrowed to `add-on|upgrade|substitution|extra|加購|加料` (the bare `加` matched normal names). MVP-gate fixture dish 4 is 260 kcal (meal floor). The date-dependent shop test now buys from `GET /progress/shop` (today's rotation).
- **`recsys.py` (new):**
  - item-to-item collaborative filtering (Amazon 2003) over 90 days of meal logs;
  - log-scaled popularity as a cold-start prior;
  - Thompson sampling on a Beta(repeat eaters, one-timers) "would eat again" posterior, seeded per user and day;
  - every signal needs ≥2 distinct students (privacy);
  - cached until the meal logs change.
- **`taste.py`:**
  - the affinity becomes content cosine + 0.5·CF + fading popularity prior + ±0.1 exploration;
  - every term is additive, so with no campus data the score equals the old one;
  - new reason "students with similar taste also order at X".
- **`planner.py`, `diversity=True` (router only):**
  - the DP keeps 4 states per total cost;
  - options 2–3 are picked by greedy DPP MAP (YouTube/Hulu style), with quality = the mode's own objective normalised over 80 plans and similarity = Tanimoto over dishes + stalls;
  - option 1 stays the mode's best;
  - `recommend()` without `diversity` is unchanged, so the exhaustive oracle test still holds.
- **Checks:**
  - `pytest -q backend/tests`: 767 passed (before the final lint-only edits);
  - food tests after them: 125 passed;
  - `ruff` is clean on the touched files (the remaining E501 in `import_menu.py` was there before).
- **Live, pitch DB, lunch + dinner, NT$300:** calories mode gives 3 different stall pairs, all 1300 kcal; it takes 24–44 ms per request, ~100 ms for 3 slots at NT$600.
- **Not changed:** WEIGHTS, relevance(), the mode sort keys, the API and the schema.
- **Known:** survival/budget may still show 3 plans from the cheapest stall, because that stall is genuinely the best kcal per NT$.
