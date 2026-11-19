# FOOD-DISCOVERY-SORTING Handoff — Milestone 1: Food Sorting & Advanced Filtering

**Owner:** Food Discovery (Member A)\
**AI agent used:** Antigravity\
**Branch / PR / Issue:** `feature/food-discovery-sorting`; Milestone 1 Approval; PR not submitted\
**Date:** 2026-10-11\
**Status:** Ready for Review (Milestone 1 Complete)

## Summary (human-readable)

Implemented Food Sorting and Advanced Filtering for NTHU BITE:
- **Backend Sorting:** Added `sort_by` options (`id`, `price_asc`, `price_desc`, `name`) with default `id` preserving backward compatibility. Deterministic secondary sorting tie-breaker orders by `Dish.id` ascending.
- **Backend Tag Filtering:** Added optional `tag` query parameter (`rice`, `noodles`, `soup`, `light`, `comfort`) querying the `Dish.tags` JSON field using SQLite `json_each`.
- **Backend Price Range:** Added optional `min_price_twd` (1..3000) validated against `max_price_twd` (`min_price_twd <= max_price_twd`).
- **Query Execution:** Filtering and sorting apply before pagination (`offset`, `limit`). Existing API behavior is preserved when new parameters are omitted.
- **Frontend Category Chips:** Added ShopeeFood-inspired category chips (`Rice`, `Noodles`, `Soup`, `Light`, `Comfort`, `All`) with monochrome toggle behavior.
- **Frontend Compact Sorting:** Added compact sort control (`Default`, `Price: Low–High`, `Price: High–Low`, `Name: A–Z`) updating results immediately.
- **Frontend Price Range:** Added Min Price (TWD) and Max Price (TWD) inputs side-by-side in the expandable filter drawer with client validation.
- **UI Guardrails:** Preserved the Instagram-inspired monochrome theme (no green tokens), responsive layouts across mobile (320px/390px) and web (>=700px), with loading, empty, and error feedback.

## Changed files

- `backend/app/modules/food/schemas.py`: Defined `SortOption` literal (`id`, `price_asc`, `price_desc`, `name`).
- `backend/app/modules/food/repository.py`: Added `SORT_ORDERS` mapping with deterministic `Dish.id` tie-breaking, tag existence filter via `json_each`, and `min_price_twd` condition in `dish_query` and `list_dishes`.
- `backend/app/modules/food/router.py`: Added `sort_by`, `tag`, and `min_price_twd` parameters with bounds checks and range validation (`min_price_twd <= max_price_twd`).
- `backend/tests/test_food.py`: Added 6 test functions covering sorting options, tie-breaking determinism, tag filtering, price range boundaries, combined filter/sort/pagination, and parameter validation.
- `apps/client/src/api/types.ts`: Added `SortOption` and extended `DishFilters` with `min_price_twd`, `tag`, and `sort_by` (minimal additive change).
- `apps/client/app/(tabs)/index.tsx`: Discover screen enhancements including category chips, compact sorting control, min-price filtering, and filter state management.
- `apps/client/tests/api.test.mjs`: Added client test verifying parameter serialization for `sort_by`, `tag`, and `min_price_twd`.
- `docs/API.md`: Updated `GET /food/dishes` contract documentation with new parameters, sorting behavior, and validation bounds.
- `docs/openapi.json`: Regenerated OpenAPI specification matching FastAPI schema.

## API / schema / shared-contract impact

- `GET /api/v1/food/dishes`: Backward-compatible additive query parameters: `sort_by`, `tag`, `min_price_twd`. Returns standard `DishPage`.
- Minimal additive typing update to `apps/client/src/api/types.ts` (`SortOption`, `DishFilters`).
- **No database migrations:** Revision remains `0005`. No schema DDL changes were introduced.
- **No changes to Codex modules:** Auth, Social, Connections, Together, Memories, Streaks, and design tokens remain completely untouched.

## Actual tests and results

- `backend/.venv/Scripts/python.exe -m pytest -q --basetemp D:\NTHU-BITE\.cache\test-temp-all -o cache_dir=D:\NTHU-BITE\.cache\pytest-all-cache --tb=short backend/tests`: **127 passed**, 1 Starlette deprecation warning (0 failures, 0 regressions).
- `backend/.venv/Scripts/python.exe -m ruff check backend/app backend/migrations backend/tests`: **Passed** (0 errors).
- `npm.cmd test` (in `apps/client`): **40 passed** (0 failures).
- `npm.cmd run typecheck` (in `apps/client`): **Passed** (`tsc --noEmit` exited 0).
- `npm.cmd run lint` (in `apps/client`): **Passed** (`eslint app src` exited 0).
- `npm.cmd run export:web` (in `apps/client`): **Passed** (Metro bundled 811 modules, exported to `dist`).
- Manual UI review: Not run on physical device.

## Known problems / incomplete criteria

- Dish catalog imagery is not yet implemented (shows "Photo unavailable" placeholder pending asset sourcing decisions).
- Planner daily saved plans and nutrition persistence remain open for future milestones.
- Popularity/recommendation ranking is intentionally deferred per Milestone 1 scope.

## Integration notes and next agent instructions

- Feature branch is `feature/food-discovery-sorting`.
- Use `python scripts/export_openapi.py` after any router/schema changes to sync `docs/openapi.json`.
- On Windows sandbox environments, always pass `--basetemp <workspace-temp-dir>` to pytest to avoid `PermissionError` in `AppData/Local/Temp`.

## Security/privacy notes

- All food discovery endpoints require valid Bearer token authentication.
- SQL queries use SQLAlchemy parameterized queries with literal wildcard escaping; no raw string interpolation.
- Price filtering is strictly validated server-side ($1–$3,000 TWD).
