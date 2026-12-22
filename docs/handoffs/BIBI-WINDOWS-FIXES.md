# BIBI-WINDOWS-FIXES Handoff — Bibi empty answers and Windows setup

**Owner:** Food, with shared Receipt, tests, requirements and API doc
**AI agent used:** Claude
**Branch / PR / Issue:** `feature/bibi-windows-fixes`, direct leader assignment (no Issue)
**Date:** 2026-12-22
**Status:** Ready for Review
**Base commit:** `477a3c4`
**Shared changes and approval links:** `backend/requirements.txt`, `backend/.env.example`,
`backend/app/modules/vision/receipt.py`, `backend/tests/test_bibi.py`, `docs/API.md`.
The leader approved these four fixes in a Claude Code conversation.

## Summary

- **Empty answers.** "something warm and comforting under 90 after my exam" returned no dishes. The
  model read it correctly, but the local parser's leftover words were restored as a dish name. When
  the model reads no name, those words match no dish, and a diet, price, tag or protein filter
  remains, Bibi now searches with those filters. A warning names the unmatched words.
- **Chinese requests on Windows.** Bibi decodes the `agy` output as UTF-8. It used the system code
  page before, which garbled names such as 牛肉麵.
- **Retired model.** The default `agy` model for Bibi and Receipt is now `gemini-helium-low`.
  `agy` 1.6.2 no longer lists `gemini-3.8-flash-low`.
- **Fresh Windows install.** `requirements.txt` adds `tzdata` on Windows only. The backend could not
  import without it, because Windows has no system time zone database.

## API / schema / shared-contract impact

No route, schema or migration change. `POST /food/bibi` can return one new warning text. A typed dish
name that exists still narrows the search. Allergen, budget and diet rules are unchanged.

## Actual tests and results

- Backend pytest: 812 passed, including four new Bibi tests.
- `scripts/test*.py` and `ml/tests`: 117 passed, 4 skipped, 2 failed. The failures were present before
  this branch: both avatar GLB files are about 22 MB and the test limit is 10 MB.
- Ruff on `backend`: 25 findings, the same count as before this branch.
- Live `agy` 1.6.2 over HTTP on a database copy: the exam request returned dishes in 5.5 s, the Chinese
  request found beef noodles in 5.6 s, and the synthetic receipt matched dish 2098 in 7.1 s. A request
  mentioning peanuts still returned no dishes.
- Not run: client tests (no client change), physical devices, camera, hotspot, real receipts.

## Known problems / follow-up

- The two oversized avatar models need compression or a leader decision on the limit.
- An existing `backend/.env` that sets `BIBI_AGY_MODEL` or `RECEIPT_AGY_MODEL` to the retired name must
  be updated by hand.

## Security/privacy notes

No change. With `agy` enabled, prompts and receipt photos are sent to Google, as already decided.
