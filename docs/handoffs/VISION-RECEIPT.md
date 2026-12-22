# VISION-RECEIPT handoff

## Windows hotspot receipt fix, 2026-11-23

- The Receipt API used the Windows code page to decode the Antigravity CLI's UTF-8 JSON. A synthetic receipt returned garbled traditional Chinese dish names. A version with a Chinese canteen name returned HTTP 502.
- `backend/app/modules/vision/receipt.py` now decodes the CLI output as UTF-8. The running hotspot backend was restarted. The fix is limited to subprocess output decoding.
- After the restart, the same synthetic receipt returned HTTP 200 in 8.63 seconds with both printed dish names intact and a total of NT$100. Physical camera capture was outside this check.
- The Vision and Receipt tests plus a UTF-8 regression check passed when run from a temporary directory because `backend/tests` was unreadable on this drive. Ruff passed for `receipt.py`. The ownership check flagged shared files and pre-existing changes in the mixed workspace.
- PR summary — Decode Receipt CLI output as UTF-8 to preserve printed names and prevent Windows decoding failures.

## BRIEF 02 — client (Sonnet)

Files: `apps/client/src/api/vision.ts` (ReceiptItem/ReceiptResult, `readReceipt`, 100 s timeout, widened Request type), `apps/client/src/components/MealFinder.tsx` (VisionPath: Dish/Receipt switch, receipt results).
Checks: `npx tsc --noEmit` pass; `npx eslint` on both files pass; `npm test` 121/121 pass.
Not run: manual UI / real device, since the backend route (BRIEF 01) was not verified here.
Notes: switching mode aborts any in-flight request and clears photo/result/error. Mode buttons are disabled while busy.

## BRIEF 01 — backend (done)

Files: `backend/app/modules/vision/receipt.py` (new), `router.py`, `schemas.py`, `backend/tests/test_vision_receipt.py` (new), `backend/.env.example`, `docs/API.md`.
Implemented `POST /api/v1/vision/receipt` per contract (6/min limiter, 503 disabled, 502 on any agy failure, matching score 0.6 name + 0.25 exact price + 0.15 store token, >=0.35, top 3). Name similarity uses the better of `name_en` and the printed name against the dish name without the `[Vendor]` prefix (small addition so Chinese dish names can match). No migration, no `main.py` change.
Checks: `pytest tests/test_vision_receipt.py` 12 passed; full `pytest -q` 638 passed; `ruff check app/modules/vision tests/test_vision_receipt.py` clean.
Manual: `read_receipt` on the synthetic receipt, real `agy`, 15 s: store 小吃部 第二餐廳, 3 items (雞腿便當 95, 滷蛋 x2 20, 紅茶(大) 25), total 140, correct.
Not run: end-to-end through a running server with real catalog data; client (BRIEF 02).
Open: enable with `RECEIPT_ENABLED=true` in `backend/.env` and restart; limiter is process-local.

- Review fix (lead, 2026-11-13): null `name_en` → "", null `qty` → 1, invalid items are dropped instead of failing the receipt (test `test_null_optionals_default_and_bad_items_are_dropped`; full pytest 639 passed).
