# OUTFIT-CODEC-01

Files: `backend/app/modules/club/outfits.py`, `backend/tests/test_outfits.py`, `apps/client/tests/avatar-studio-catalog.test.mjs` (hair expectation only), `docs/API.md` (one line).

- New code version 10: clothing index 6 bits; colour tags (v9 style) only when custom colours exist (count > 0). Used only when a clothing index + 1 > 31 (chef apron). v7/8/9 unchanged.
- v9 and v10 layouts can share a code length, so `CODE_LENGTHS` now maps length to a list of layouts and `decode_code` tries each (version nibble + checksum + canonical re-encode decide).
- Tests: fixed v7/v8/v9 codes from origin/main's encoder, v10 round-trip (plain, custom colour + accent), tamper/padding/length rejection.
- Client does not encode/decode outfit codes (`AvatarStudio.tsx` only mentions the `BITE-` prefix text; not changed).

Checks: `pytest backend/tests/test_outfits.py backend/tests/test_avatar*.py` 241 passed; client `npm test` 144 pass, 0 fail. Full backend run: see report.
