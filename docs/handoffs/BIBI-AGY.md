# BIBI-AGY handoff

## BRIEF 02 (client)

- Changed: `apps/client/src/api/bibi.ts` (provider `'agy'`, Request type widened, 75000 ms timeout), `apps/client/src/components/BibiSearch.tsx` (Thinking shows "Bibi is reading your story…" after 4 s, timer cleared on unmount; `agy` footer text).
- Checks: `npx tsc --noEmit` pass; `npx eslint` on both files pass; `npm test` 121/121 pass.
- Not run: manual UI at 390 px (warnings were not touched; the existing render path is unchanged).
- Follow-up: reply() in BibiSearch.tsx now maps unsupported items to readable words (soft + dishes, allergens-only empty, empty fallback); tsc, eslint, npm test pass.

## BRIEF 01 — backend (Sonnet implementer)

Files: `backend/app/modules/food/bibi.py`, `backend/tests/test_bibi.py`, `backend/.env.example`, `docs/API.md` (bibi row + settings paragraph), `docs/handoffs/INDEX.md`.
- Added `provider`/`agy_model`/`agy_bin` settings, shared `INSTRUCTIONS`, `agy_intent` (list argv, no shell, temp cwd + schema file), soft-constraint search with warning, allergens/invalid numbers/no-verifiable-filter still empty, local unsupported items (except `unrecognized`) re-added after any provider, `"agy"` in `BibiResponse.provider`.
- Extra (not in the brief, needed for soft search to work): `local_intent` now strips the words matched by `UNSUPPORTED_PATTERNS` from the name-search remainder; otherwise "soft rice" searched dish name "soft" and returned nothing.
- Tests changed for the superseded rule: removed `soft vegan rice`, `non-spicy rice`, `rice without pork`, `vegan food near me`, `healthy rice` from `test_local_does_not_drop_unknown_or_unsupported_constraints`; `test_known_unsupported_constraints_never_go_to_provider` (soft/spicy rice now return dishes, `peanut free rice` still empty, provider still not called); `high protein under 90` assertion in `test_quantified_protein_budget_and_random_stay_inside_catalog` now expects dishes [1, 2].
- New tests: three stories, 6 agy failure modes, allergen kept, invalid numbers blocked, no-verifiable-filter empty, settings parsing, argv has `--sandbox` and no shell.
- Checks: `pytest tests/test_bibi.py -q` 63 passed; full `pytest -q` 626 passed (run before a line-wrap-only edit to the tests); `ruff check` on both files passed.
- Manual: real `agy_intent` with a Japan-friend vegan noodles story: 13 s, returned diet vegan, max 199, tag noodles, unsupported [location]. Output shape matched `status`/`structured_output`.
- Not run: real end-to-end HTTP call through the endpoint; client brief 02.
- Open: `agy` sends user prompts to Google (leader accepted in DECISIONS.md). `known_unsupported`/`negated` gates remain Gemini-only.

## BIBI-NIGHT (2026-11-13)

- Changed `apps/client/src/components/BibiSearch.tsx`: local `HERO = { field, fieldPressed, ink }` (#FFF4E0, #FFE7BD, #1B1B1B) used by idea chips (bg, border, text) and the prompt input. Chip text/bg contrast is about 16:1 in both themes. Heading (`onAccent` on amber) and placeholder (#6A6A6A on #FFF4E0, about 4.9:1) were already readable, left unchanged.
- Checks: tsc, eslint BibiSearch, npm test (121 pass), export-test, demo-journey (all PASS, Day and Night).
- Screenshots: night-bibi-results.png shows cream chips with dark text on the amber hero. day-bibi-results.png shows the same page with a dark page background; it looks identical to the night one, so it may be a stale or mis-themed capture (not investigated).
- Follow-up: demo-journey.mjs now always seeds the pass theme ('day' or 'night'); before, Day used 'auto' and rendered Night after 18:00 Taipei.
