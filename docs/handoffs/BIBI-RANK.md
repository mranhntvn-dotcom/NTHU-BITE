# BIBI-RANK Handoff — Bibi best-match ranking

**Owner:** Food (leader direct assignment, no Issue)
**AI agent used:** Claude
**Branch:** `sprint/2026-11-12`
**Date:** 2026-11-14
**Status:** Brief 01 and Brief 02 ready for review

**Shared changes and approval:** `POST /food/bibi` contract, approved in `DECISIONS.md` "Bibi best-match ranking — 2026-11-14".

## Brief 01 — backend

### Summary
Prompt limit 1000. Intent gains `min_price_twd`, `cuisine`, `prefer`, `avoid`, `novelty`, `order=best_match` (default); response gains `reasons`. Local parser reads ranges (`NT$100–200`, `100-200 TWD`, `$100 to $200`, `between 100 and 200 dollars`, `budget is around NT$150`), meat/avoid/novelty/Taiwanese/cheapest words. Add-ons, drinks and desserts are dropped unless asked. best_match scores in Python, 2 dishes per stall max. Novelty reads the caller's own MealLog (14 days) via `bibi_rank.recent_dish_ids`.

### Changed files
- `backend/app/modules/food/bibi.py` — contract, `local_intent`, `price_ranges`, `constrained_intent`, `INSTRUCTIONS`, `search`.
- `backend/app/modules/food/bibi_rank.py` (new) — `meal_only`, `score`, `pick`, `best_match`, `reasons_for`.
- `backend/tests/test_bibi.py`, `docs/API.md`, `docs/handoffs/INDEX.md`.

### Existing tests changed
- `generated()` helper: added the new required intent fields (the schema now requires them).
- `test_bibi_rejects_invalid_request`: `"x" * 501` became `"x" * 1001`.
- `test_quantified_protein_budget_and_random_stay_inside_catalog`: "high protein under 90" now compares sorted ids (best_match puts Egg noodles first by budget fit).

### Behaviour notes (decisions I made)
- `total` = matches after hard filters AND the meal-only filter, for every order. `price_asc`/`random` now load all hard-filter rows and sort/sample in Python (same result as before).
- Bare "no/not" with no avoid word still adds `unrecognized`; "no idea" in the story does not matter because avoid words were found. EXHAUSTED local intent still carries `unrecognized` because "rice dishes, noodles" is two tags (existing rule); it still searches because a budget was read.
- Local `order` is now `best_match` unless "cheapest" (price_asc) or random; `reasons` for `random` are filled too (no novelty reason, no profile built).
- Gemini path unchanged (still skipped when the prompt has negation or known unsupported words).
- Literal meat words (chicken, ...) stay in the leftover text, so a short prompt "chicken rice" still name-filters as before; "meat" is consumed.

### Actual tests and results
- `pytest tests/test_bibi.py -q` — 82 passed.
- `ruff check` on bibi.py, bibi_rank.py, test_bibi.py — passed.
- Full `cd backend && pytest -q` — 658 passed (after the review fix below).

### Not run
- Manual agy run on the real endpoint (step 7) and the build_profile latency check on the real DB. agy accepting the larger schema (pattern on `prefer`/`avoid` items) is untested.

### Open issues
- Tie-in: `docs/API.md` row updated; no schema/migration change.

### Review fix (2026-11-14)
- `bibi_rank.py`: avoid words expand to families matched against the dish name (spicy/chili/chilli/mala/hot; fried/oily/greasy/crispy), -3 once per matched family. Intent contract unchanged.
- Prefer: +3 for the first distinct match, +0.5 for each further one.
- Tests: new `test_avoid_families_and_prefer_do_not_stack`; the `market` fixture dish "Chicken Katsu Rice" renamed "Chicken Teriyaki Rice" (katsu is now a fried-family word and would drop out of the top 5).
- Checks: test_bibi.py 82 passed, full backend 658 passed, ruff on the three files clean. (`ruff check app` has an unrelated pre-existing E501 in `import_menu.py`.)

## Brief 02 — client

- `apps/client/src/api/bibi.ts`: `BibiSearchResult` has the new intent fields, the `order` union with `best_match`, and `reasons`.
- `apps/client/src/components/BibiSearch.tsx`: `maxLength` 1000; `n/1000` counter from 800 chars; up to 2 reason chips per dish with an accessibility label; "Ranked by best match · " footer prefix; "best match" in the understood chips. Reasons are read with a guard, so an old server without `reasons` shows no chips.
- Review fixes: the counter label now reads the number ("n of 1000 characters used"); the understood chips show the min price (`NT$ 100–200` / `from NT$ 100`).
- Checks (after both rounds): `npx tsc --noEmit` pass; `npx eslint` on both files pass; `npm test` pass (121/121).
- Not run: manual 390 px Day/Night check; the client against the live backend.
