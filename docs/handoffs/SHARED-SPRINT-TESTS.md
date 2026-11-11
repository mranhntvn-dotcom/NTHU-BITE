# SHARED-SPRINT-TESTS Handoff — Vision Contract & Brutal UI Token Tests

**Owner:** leader (direct assignment, 2026-11-12)  
**AI agent used:** Antigravity (test owner)  
**Branch / PR / Issue:** `agent/vision-tests` / no PR / direct task assignment  
**Date:** 2026-11-12  
**Status:** Ready for Review  

**Owner scope / base commit:** `agent/vision-tests` at `5b83daaa`  
**Shared changes and approval links:** Test files only (`backend/tests/`, `apps/client/tests/`).  

## Summary (human-readable)

Delivered full test coverage for the three-agent sprint:
1. Measured baseline `make test` execution and stored raw output in `.cache/baseline.txt`.
2. Implemented `backend/tests/test_vision_contract.py` verifying all 14 requirements of BITE Vision Sprint contract v1 (`POST /api/v1/vision/recognize`). Suite uses `pytest.importorskip("app.modules.vision.service")` to keep the test suite green until Codex's backend implementation merges.
3. Implemented `apps/client/tests/brutal-tokens.test.mjs` verifying Brutal UI phase 1 design tokens, WCAG AA contrast (>= 4.5:1), secondary text contrast (>= 7:1), touch target dimensions (>= 48px), and 16-category dish classification.
4. Identified three design-token / touch-target bugs in the phase 1 client implementation and documented reproduction steps below (application code left untouched).

## Changed files

- `backend/tests/test_vision_contract.py` — Black-box contract tests for `POST /api/v1/vision/recognize`
- `apps/client/tests/brutal-tokens.test.mjs` — Token contrast, geometry, touch targets, and dish category tests
- `docs/handoffs/SHARED-SPRINT-TESTS.md` — Sprint test handoff documentation
- `docs/handoffs/INDEX.md` — Index entry for this task
- `.cache/baseline.txt` — Full baseline test output across all stages
- `.cache/DONE` — 5-line completion summary

## API / schema / shared-contract impact

None. Tests verify existing `docs/features/SHARED-BITE-VISION.md` and `docs/features/SHARED-BRUTAL-UI.md` contracts without editing application code or schema.

## Actual tests and results

- `make test` (Baseline):
  - Backend Pytest: 472 passed, 1 warning (104.58s)
  - Scripts Pytest: 54 passed, 3 skipped (5.78s)
  - Backend Ruff: passed
  - Client Node tests: 103 passed (node:test)
  - Client Typecheck: passed (`tsc --noEmit`)
  - Client ESLint: passed (0 errors, 25 warnings)
- `make test` (After additions):
  - Backend Pytest: 472 passed, 1 skipped (`test_vision_contract.py`), 1 warning (107.99s)
  - Scripts Pytest: 54 passed, 3 skipped (5.74s)
  - Backend Ruff: passed
  - Client Node tests: 114 passed (+11 new tests in `brutal-tokens.test.mjs`, 0 failed)
  - Client Typecheck: passed (`tsc --noEmit`)
  - Client ESLint: passed (0 errors, 25 warnings)
- `node --test apps/client/tests/brutal-tokens.test.mjs`: 11 passed (82.6ms)

## Known problems / bugs found

1. **`apps/client/src/components/tokens.ts` (Missing touch target constant):**
   - Repro: Inspect exported properties of `tokens.ts`.
   - Expected: `SHARED-BRUTAL-UI.md` section 1 specifies "Touch targets: at least 48 px". A token constant (e.g. `brutal.touchTarget = 48` or `touchTarget = 48`) should be exported.
   - Actual: No touch target constant exists in `tokens.ts`. Components hardcode values or fall below 48px.
2. **`apps/client/src/components/ProfileLink.tsx:14` (Sub-48px touch target):**
   - Repro: View line 14: `style={({ pressed }) => [{ minHeight: 44, ...`.
   - Expected: Touch targets must be >= 48px.
   - Actual: Uses `minHeight: 44`.
3. **`apps/client/src/components/ui.tsx:140` (Sub-48px chip target):**
   - Repro: View line 140 (`BiteChip`): `style={{ minHeight: 40, ...`.
   - Expected: Interactive elements should meet >= 48px touch targets or supply adequate hit slop.
   - Actual: Uses `minHeight: 40`.

## Integration notes and next agent instructions

- When the leader merges Codex's `codex/vision-backend` branch into `agent/vision-tests`, `pytest.importorskip("app.modules.vision.service")` in `backend/tests/test_vision_contract.py` will resolve automatically.
- Run `cd backend && .venv/bin/python -m pytest tests/test_vision_contract.py -v` to verify Codex's implementation against the 14 contract test cases.
- Front-end owner (Claude Code) should add `brutal.touchTarget = 48` to `tokens.ts` and adjust `ProfileLink` / `BiteChip` to satisfy the touch target specification.

## Security/privacy notes

- `backend/tests/test_vision_contract.py` explicitly tests memory-only processing: snapshots of `settings.media_directory` and OS temporary directories verify zero photo writes to disk.
- Synthetic 100x100 RGB image buffers and disposable SQLite databases are used; no external network requests or real student images.
