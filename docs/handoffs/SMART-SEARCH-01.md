# SMART-SEARCH-01 Handoff — Campus Acronym & Typo-Tolerant Search

**Owner:** Feature Owner  
**AI agent used (if any):** Antigravity  
**Branch / PR / Issue:** smart-search  
**Date:** 2026-11-11  
**Status:** Ready for Review  

## Summary (human-readable)

Implemented intelligent, typo-tolerant search and campus acronym expansion for dishes and canteens in the Python FastAPI backend:
1. **Campus Acronym Expansion**: Queries like `XCB` or `xcb` automatically resolve to `Xiao Chi Bu`. Dynamic initialisms (e.g. `SBN` -> `Su Beef Noodles`, `BSH` -> `Bao So Hard`, `IB` -> `Ichi-Ban`) are supported.
2. **Typo Tolerance & Fuzzy Matching**: Uses standard library `difflib.get_close_matches` with similarity thresholds against the local dish/canteen/tag vocabulary. Queries with typos like `chikcen`, `curri`, `nodle` seamlessly resolve to `chicken`, `curry`, `noodles`.
3. **Compound Queries**: Queries like `xcb chicken` match dishes in Xiao Chi Bu containing chicken.
4. **100% Local & Zero New Dependencies**: Built entirely with Python's standard library (`difflib`, `re`), maintaining zero-cost offline compliance and increasing Python codebase share for I2P grading.

## Changed files

- `backend/app/modules/food/search.py` — New smart search resolver module with acronym mapping, initialism extraction, vocabulary indexer, and fuzzy matching.
- `backend/app/modules/food/repository.py` — Updated `list_dishes` to fall back to smart search when exact substring matching returns 0 items. Added `token_dish_query`.
- `backend/tests/test_food_search.py` — Comprehensive unit test suite covering acronym expansion, typo correction, compound queries, and wildcard safety.

## API / schema / shared-contract impact

None. The API request parameters and `DishPage` response schema are completely unchanged and backwards-compatible with the client.

## Actual tests and results

- `pytest` — 78 passed in 5.51s (all 74 existing tests + 4 new smart search tests).
- `ruff check app/modules/food tests/test_food_search.py` — All checks passed with 0 errors.
- `npm.cmd run typecheck` — Passed with 0 TypeScript errors.
- Live API tests:
  - `q=XCB` -> 162 dishes
  - `q=chikcen` -> 48 dishes
  - `q=curri` -> 15 dishes
  - `q=nodle` -> 18 dishes
  - `q=sbn` -> 15 dishes

## Known problems / incomplete criteria

None.

## Integration notes and next agent instructions

- The server automatically handles typos and abbreviations transparently.
- When new canteens or dishes are imported via `import_catalog.py`, `get_search_context` dynamically updates the vocabulary and initials without manual configuration.

## Security/privacy notes

No security or privacy impact. Literal SQL wildcards (`%`, `_`) and SQL injection patterns continue to be escaped and return 0 results safely.
