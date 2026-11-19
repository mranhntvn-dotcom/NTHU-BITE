# CODEX-AVATAR-HEX-COLORS handoff

**Owner** Shared Avatar. Direct leader assignment on 2026-11-19  
**Agent** Codex  
**Branch and base** `agent/codex-hex` based on the starting `feature/ui-avatar-special` commit `c141020`  
**Status** Ready for review, with browser and native UI verification pending  
**Scope and approval** The [direct assignment](../agent-prompts/CODEX-AVATAR-HEX-COLORS.md) authorizes an additive avatar API and outfit-code change. No GitHub issue or PR.

## Summary

- Clothing, accessories, hair and eyes accept six-digit hex colors alongside the existing swatches. Skin and Randomize continue to use catalog swatches.
- Avatar Studio offers a Custom picker with a validated hex field, live chip, 24 presets, hue and lightness strips, and up to six recent colors. Recents use browser storage or the existing Expo SecureStore on native. The picker still works if storage is unavailable. [React Native Pressable](https://reactnative.dev/docs/pressable) · [React Native accessibility](https://reactnative.dev/docs/accessibility) · [Expo SecureStore](https://docs.expo.dev/versions/latest/sdk/securestore/)
- Accent-capable clothing accepts an optional custom accent. The automatic accent blends a dark base 25% toward white or a light base 25% toward black, using weighted RGB brightness 128 as the cutoff. The Studio lets users restore the automatic accent.
- Named reward swatches retain their labels and unlock requirements. Custom choices are shown as hex values.

## Changed files

- `backend/app/modules/club/avatar_catalog.py` validates color choices and accent eligibility, normalizes hex, and preserves the existing JSON shape for named swatches.
- `backend/app/modules/club/outfits.py` encodes and decodes custom-color version-9 codes and reads version 7 and 8.
- `apps/client/src/api/character.ts`, `apps/client/src/avatar/AvatarStudio.tsx`, `resolveLook.ts`, `hexColor.ts`, and `studio/{CustomColors.tsx,StudioOptions.tsx,catalog.ts}` add the picker, draft changes and rendering.
- `backend/tests/test_avatar_hex_colors.py`, `backend/tests/test_avatar_v3.py` and three `apps/client/tests/avatar-*.test.mjs` files cover validation, progression locks, code fixtures and round-trips, client request encoding, tinting and draft changes.
- `docs/API.md` and `docs/SCHEMA.md` describe the additive fields, rendering rule and code layout.

## API and storage

Existing endpoints use the same profile and saved-outfit JSON columns. No database migration or dependency addition. Valid custom colors are returned in uppercase. A serializer omits absent accents. A version-9 code has a 169-character bound and the existing CRC-16 and canonical re-encoding checks. Looks with only swatches keep their exact version-7 or version-8 codes. The server encodes share codes. The client contract test uses the same known version-9 fixture as the backend encoder test. [Pydantic serialization](https://docs.pydantic.dev/latest/concepts/serialization/)

## Actual checks

| Check | Actual output |
| --- | --- |
| `cd backend && ../.venv/bin/python -m pytest -q` | Ran under a 45-second cutoff and timed out with exit 124 and no pytest summary. Sending a byte through a connected local socket pair reproduced `PermissionError(1, 'Operation not permitted')`. |
| `cd backend && PYTHONPATH=../.cache/avatar-hex/pytest-env ../.venv/bin/python -m pytest -q` | Exit 0. `746 passed, 1 warning in 228.61s (0:03:48)`. Starlette warned about the deprecated AnyIO BlockingPortal alias. The ignored shim uses an anonymous pipe for asyncio's thread wakeup. |
| `cd apps/client && npm run typecheck && npm run lint && npm test` | Typecheck exited 0. ESLint exited 0 with `24 problems (0 errors, 24 warnings)`. The test runner exited 1 with `25` files, `24` passed and `1` failed, `tests/api.test.mjs`. |
| `NODE_OPTIONS=--test-isolation=none npm test` | Exit 1. `139` tests passed and `1` failed. The failing test was `real localhost HTTP round trip sends login JSON and authenticated filters` at `tests/api.test.mjs:156`, with `listen EPERM: operation not permitted 127.0.0.1`. |
| Node run with only the localhost test excluded | Exit 0. `139` passed, `0` failed. Avatar-only run with `node --test --test-isolation=none tests/avatar-*.test.mjs` exited 0 with `40` passed, `0` failed. |
| `npm run export:web -- --output-dir ../../.cache/avatar-hex/web` | Exit 0. `Exported: ../../.cache/avatar-hex/web`. |
| Chromium launch | Exit 1. `sandbox_host_linux.cc:41` reported `shutdown: Operation not permitted (1)`. Browser layout and interaction at 390 px and 1280 px, native UI, physical keyboard and screen-reader use remain unverified. |
| Targeted Ruff and `git diff --check` | Exit 0. Ruff printed `All checks passed!`. |
| Layered outfit smoke check | Exit 0. `Layered look with 6 garments and 3 accessories round-tripped in 144 characters.` |
| Scope check with the 17 task paths declared | `origin/main` exited 1 with `changed paths: 71` and flagged inherited base-branch files. The assigned starting commit `c141020` exited 0 with `changed paths: 17` and `PASS: file ownership only; task boundaries, approvals and tests still need review.` |

Logs are in `.cache/avatar-hex/` in this worktree. The first shim run reported
`1 failed, 744 passed, 1 warning` because the old negative case treated valid
black hair hex as invalid. That case now uses a five-digit hex.

## Known problems and integration

Verify the picker on 390 px and 1280 px viewports and on a native device with the keyboard and a screen reader. Check preview, base and accent application, automatic accent, recents after reopening, and sharing a version-9 code between clients. Current server and client should ship together for custom-color writes and previews. Review affected avatar surfaces before merge.

## Security and privacy

The API validates RGB as six ASCII hex digits and uses it only for tints. Authenticated owner writes still enforce reward swatch ownership, including when an RGB override can reproduce the same visual result. Code decoding is read-only. Recents contain only RGB values and stay in local device/browser storage.

## PR draft

**Title** Add custom hex colors to Avatar Studio

**Body** Add base and optional accent editing for supported avatar slots, preserve named reward unlock checks and introduce checksummed version-9 outfit codes. Existing appearances and version-7 and version-8 codes load as before. See this handoff for required check results and remaining device verification.
