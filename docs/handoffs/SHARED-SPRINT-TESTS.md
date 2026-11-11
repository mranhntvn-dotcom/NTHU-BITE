# SHARED-SPRINT-TESTS Handoff — Vision Contract & Brutal UI Token Tests

**Owner:** leader (direct assignment, 2026-11-12)  
**AI agent used:** Antigravity (test owner)  
**Branch / PR / Issue:** `agent/vision-tests` / no PR / direct task assignment  
**Date:** 2026-11-12  
**Status:** Ready for Review  

**Owner scope / base commit:** `agent/vision-tests` after merge `dffbd35`  
**Shared changes and approval links:** Test files only (`backend/tests/`, `apps/client/tests/`).  

## Summary (human-readable)

Delivered full test coverage and MVP gate journey for the sprint:
1. Measured baseline `make test` execution and stored raw output in `.cache/baseline.txt`.
2. Implemented `backend/tests/test_vision_contract.py` verifying all 14 rules of Sprint contract v1 (`POST /api/v1/vision/recognize`). Following leader's merge of `agent/vision-backend` (`dffbd35`), 26/27 contract tests pass (44/45 including `test_vision.py`). The single remaining failure (`test_status_unsure_when_top_confidence_below_threshold`) tests raw model probability < threshold, which is currently being updated in Codex's slice per clarified contract.
3. Implemented `apps/client/tests/brutal-tokens.test.mjs` verifying Brutal UI tokens (WCAG AA text contrast >= 4.5:1, inkSoft >= 7:1, motion, slab/shadows, touch targets, 16-category dish classification). Client test suite: 114 passed.
4. Identified three token/touch-target bugs in phase 1 (confirmed fixed on `agent/brutal-phase3`).
5. Implemented `backend/tests/test_mvp_gate_journey.py` executing the complete '18-24 November' MVP gate journey across accounts, Discover, Planner, Social, mutual follows, Together table, shared meal log, Memories, and Streak, including strict rejection of a third outsider account.

## Changed files

- `backend/tests/test_vision_contract.py` — Black-box contract tests for `POST /api/v1/vision/recognize`
- `backend/tests/test_mvp_gate_journey.py` — Multi-agent end-to-end MVP gate journey test
- `apps/client/tests/brutal-tokens.test.mjs` — Token contrast, geometry, touch targets, and dish category tests
- `docs/handoffs/SHARED-SPRINT-TESTS.md` — Sprint test handoff documentation
- `docs/handoffs/INDEX.md` — Index entry for this task
- `.cache/baseline.txt` — Full baseline test output across all stages
- `.cache/DONE` — 5-line completion summary

## API / schema / shared-contract impact

None. Tests verify existing `docs/features/SHARED-BITE-VISION.md`, `SHARED-BRUTAL-UI.md`, and `ROADMAP.md` MVP gate flows without modifying application code or schemas.

## Actual tests and results

- `backend/.venv/bin/python -m pytest backend/tests/test_mvp_gate_journey.py -v`:
  - 1 passed in 0.89s (complete Alice + Bob + Charlie gate flow).
- `backend/.venv/bin/python -m pytest backend/tests/test_vision_contract.py backend/tests/test_vision.py -v`:
  - 44 passed, 1 failed (expected: raw probability threshold boundary under review by Codex).
- `cd apps/client && npm test`:
  - 114 passed (node:test, +11 tests in `brutal-tokens.test.mjs`).
- `backend/.venv/bin/python -m ruff check backend/`:
  - All checks passed (Ruff line length 100 enforced).
- `cd apps/client && npm run typecheck && npm run lint`:
  - Typecheck passed (0 errors), ESLint passed (0 errors, 25 warnings).

## Known problems / bugs found

1. **`test_status_unsure_when_top_confidence_below_threshold`:**
   - Contract clarification: `status` evaluates against the model's raw probability before candidate score renormalization. Codex is updating the service check; test kept as specified.
2. **Brutal UI phase 1 touch targets (Bugs #1-#3):**
   - Reported missing touch target constant in `tokens.ts` and sub-48px heights in `ProfileLink` (44px) and `BiteChip` (40px). Leader confirmed fixes applied on `agent/brutal-phase3`.

## Integration notes and next agent instructions

- `test_mvp_gate_journey.py` exercises the cross-module integration required for the 18-24 Nov MVP pitch.
- Once Codex updates raw threshold evaluation in `app/modules/vision/service.py`, all 27/27 contract tests in `test_vision_contract.py` will be green.

## Security/privacy notes

- Vision contract tests enforce zero photo disk writes (processed strictly in memory).
- Journey tests verify that non-friends and outsiders cannot access private/friends posts, private table joins, uninvited session acceptance, meal photos, or participant memories.
