# PITCH-AGY-DEBUG Handoff — Bibi and Receipt rehearsal

- **Owner:** Food and shared Receipt
- **Agent:** Codex
- **Branch / assignment:** `pitch/agy-hotspot-20261123`, direct assignment for the 2026-11-23 pitch
- **Status:** Ready for review. Physical camera test pending.

## Summary

- The running rehearsal Uvicorn process inherited `BIBI_ENABLED=false`. Process variables take precedence over `backend/.env`. The isolated server picked up Bibi and Receipt when started with both enabled.
- [Bibi parser](../../backend/app/modules/food/bibi.py) now accepts an integer budget followed by a sentence-ending period and removes the whole `non-spicy` phrase from the dish-name query. Spice remains an unverified preference.
- [Receipt client](../../apps/client/src/api/vision.ts) allows 130 seconds for upload plus server work. Bibi retains its 75-second deadline against the server's 70-second subprocess timeout.
- [Meal Finder](../../apps/client/src/components/MealFinder.tsx) requests iOS camera permission before opening the camera, with a photo-library option if permission is denied.

## API, schema and privacy

No API or database schema changes. Live HTTP used a copy of `pitch.db` on port 8020. The CLI received synthetic prompts and a synthetic receipt. The existing sandbox, temporary image handling and authenticated routes apply.

## Checks

- Direct `agy` 1.5.13 with the application argument lists and temporary working directories. Bibi 5.28 s and Receipt 7.83 s, both exit 0 with structured output and empty stderr.
- Actual TypeScript client against the isolated HTTP server. Three Bibi prompts returned HTTP 200, `provider=agy` and five dishes each in 8.31, 4.14 and 4.66 s. Receipt returned HTTP 200 in 10.25 s, read NT$100 and ranked the correct catalog item first.
- Pytest for Bibi, Receipt, Vision and the Vision contract: 149 passed. Ruff passed. Client typecheck, ESLint on changed source and all 156 Node tests passed.
- Scope check against `origin/main` flagged the unrelated untracked `apps/client/e2e/.shot-tmp.mjs`, which was left in place.
- Physical Android/iPad camera capture and Expo Go were not run.

## Pitch startup

From `backend/`, remove any inherited `BIBI_ENABLED=false` or set `BIBI_ENABLED=true BIBI_PROVIDER=agy RECEIPT_ENABLED=true` on the approved pitch launch command. Use the account that is signed in to `agy`. If the launch environment lacks it on PATH, use its absolute path for both `BIBI_AGY_BIN` and `RECEIPT_AGY_BIN`. The running team services were left in place.

## PR description

Keep sentence punctuation and soft spice requests from blocking Bibi, let receipt uploads finish within the client deadline, and request iPad camera permission before opening the picker. Verified on a pitch database copy with the actual CLI and client transport.
