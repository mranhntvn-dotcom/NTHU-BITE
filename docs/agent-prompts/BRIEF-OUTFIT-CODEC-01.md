# BRIEF-OUTFIT-CODEC-01 — Outfit codes for more than 31 clothing items + stale client test

**Task:** AVATAR (leader 2026-11-21: "fix the existing bugs", approved changing the outfit code format). **Owner:** Sonnet implementer.

**Work tree:** `/tmp/claude-1000/-media-karl-kulus-Data-NTHU-BITE/5f2c33ea-aa5a-4c62-aaf0-aa21d4dd1049/scratchpad/blender` (branch `feature/blender-pipeline`). Use absolute paths; the repo `.venv` is symlinked there.

Codex is regenerating avatar assets in this same tree right now. **Touch only the Allowed files.**

## Problem
- The catalog now has 3 more clothing items (NTHU puffer, bubble-tea beanie, chef apron; see `backend/app/modules/club/avatar_catalog.py`).
- Saving a look that contains the chef apron as an outfit fails: the outfit code packs clothing indices in a field that holds at most 31 items. See `encode_code`/`decode_code` and `CODE_LAYOUTS` in `backend/app/modules/club/outfits.py` (around lines 56–130).
- `backend/tests/test_outfits.py` already has new tests for this that fail (4 failures).
- One client test still asserts the old hairstyle list. The catalog now has 8 styles, including `knight_long` and `swept_spiky`.

## Acceptance
1. **New code version** (e.g. 10) with wider clothing indices (≥6 bits), used **only** when a look needs an index above the old limit. `encode_code` keeps choosing the smallest version that fits, as today.
2. **Backward compatible:**
   - every code of versions 7, 8 and 9 decodes exactly as before;
   - add tests that decode one fixed, hard-coded code string per old version and compare against the expected look (generate those strings from `main`'s encoder before your change, e.g. via `git show origin/main:backend/app/modules/club/outfits.py` in a temp module);
   - round-trip tests for codes containing the apron, puffer and beanie.
3. Checksum, length, alphabet and rejection rules (aliases, padding, invalid indices) keep working for the new version, with tests.
4. `docs/API.md`: if it documents outfit code versions, add the new one.
5. **Client test:** update only the expectation in the test that lists hairstyles, to the current catalog. No product code change. Find it by running the client suite.

## Allowed files
- `backend/app/modules/club/outfits.py`
- `backend/tests/test_outfits.py`
- the single client test file under `apps/client/tests/` that asserts the hairstyle list
- `docs/API.md` (outfit code section only, if present)
- `docs/handoffs/OUTFIT-CODEC-01.md` (new)

## Checks
- `cd <worktree> && .venv/bin/python -m pytest -q backend/tests/test_outfits.py backend/tests/test_avatar*.py`
- `cd <worktree> && .venv/bin/python -m pytest -q backend/tests` (report counts; failures caused by Codex's in-progress asset work are listed, not fixed)
- `cd <worktree>/apps/client && PATH=<worktree>/.venv/bin:$PATH npm test`

## Stop if
- The client also encodes or decodes outfit codes (search `apps/client/src` for the code format) and would need a matching change. Report it with file:line and stop.

## Handoff
`docs/handoffs/OUTFIT-CODEC-01.md` in the worktree. Do not commit.
