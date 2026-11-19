# CODEX-AVATAR-BODY-SETS handoff

**Owner** Shared Avatar, direct leader assignment on 2026-11-19  
**Agent** Codex  
**Branch and base** `agent/codex-avatar` at `702c567`, also `origin/main`  
**Status** Ready for review, with partner assets and visual verification pending  
**Scope** The avatar catalog, validation, Studio, tests and avatar documentation listed in the [assignment](../agent-prompts/CODEX-AVATAR-BODY-SETS.md). Medium-impact catalog and outfit-code additions. No issue number or PR.

## Summary

- Studio shows the selected body's face, hair and clothing options, including shared clothing. Randomize uses those same sets. Body switching updates fields at their source defaults, keeps compatible custom choices and replaces incompatible garments or Special hairstyles.
- The server validates accessory ID, colour and declared point, with a cap of four and one per point. The four supplied accessories cover three distinct points because two use the face.
- Outfits has five one-tap Special presets, filtered by body. They replace hair, clothing and accessories while retaining other draft values. The existing required-layer rules are why Blindfold Sorcerer and Black Swordsman use a black tee under the coat and Curse King wears black loafers.
- Studio uses existing registered icons while the new icons are pending. The renderer skips missing meshes, logs each missing name once in development and shows underlayers when the requested dress is absent.

## Changed files

- `backend/app/modules/club/avatar_catalog.py`, `wardrobe.py`, `outfits.py` define the catalog, validate writes and encode/decode looks.
- `apps/client/src/api/character.ts` and `apps/client/src/avatar/` carry the catalog types, Studio choices, icon fallbacks, mesh visibility and per-mesh tints.
- `backend/tests/test_avatar_accessories.py`, `test_avatar_v1.py`, `test_avatar_v3.py`, `test_outfits.py` and `apps/client/tests/avatar-*.test.mjs` cover the new choices and existing behaviour.
- `docs/API.md` and `docs/SCHEMA.md` document the stored JSON and code layout.

## API and storage

The v3 catalog appends entries and publishes `presets`, body sets and accessories. Original faces and hairstyles remain valid on either body for existing/custom looks. New saves reject body-only clothing against the wrong body with HTTP 422. An owner can retain a previously saved skirt or dress on the boy body using their avatar or a private slot. Legacy v3 appearances and slots still load.

Original outfit codes preserve their exact 39-character version-7 representation. New indices or accessories use the 44-character version-8 layout. Both formats decode with the existing checksum and canonical re-encoding checks. Storage uses the existing avatar and slot JSON. No database migration.

## Actual checks

| Command | Result |
| --- | --- |
| `cd backend && ../.venv/bin/python -m pytest -q` | The standard run timed out at 45 seconds with no pytest summary (exit 124). A traced reproduction stopped in the AnyIO portal during Starlette TestClient setup. A minimal socket-pair write reproduced `PermissionError(1, 'Operation not permitted')`. |
| `cd backend && PYTHONPATH=../.cache/avatar-body-sets/pytest-env ../.venv/bin/python -m pytest -q` | Exit 0. `693 passed, 1 warning in 322.76s (0:05:22)`. Starlette warned about the deprecated AnyIO BlockingPortal alias. The ignored test shim uses a local anonymous pipe for asyncio's thread wakeups. |
| `cd apps/client && npm run typecheck && npm run lint && npm test` | Typecheck exited 0. ESLint printed `24 problems (0 errors, 24 warnings)` and exited 0. The test runner reported `23` passing files and `1` failing file. `tests/api.test.mjs` failed at “real localhost HTTP round trip sends login JSON and authenticated filters” with `listen EPERM: operation not permitted 127.0.0.1`. All avatar files passed. |
| Node supplemental runs | All tests except the single localhost case passed (`134` passed, `0` failed). The avatar-only run reported `35` passed, `0` failed. |
| `npm run export:web -- --output-dir ../../.cache/avatar-body-sets/web` | Exit 0. `Exported: ../../.cache/avatar-body-sets/web`. |
| Targeted Ruff and `git diff --check` | Exit 0. Ruff printed `All checks passed!`. |
| `python -m ruff check backend` | Exit 1 for an existing `E501 Line too long (103 > 100)` at `backend/app/modules/food/import_menu.py:3:101`. The same result reproduced against the file at `HEAD`. |
| Chromium launch | Failed with `sandbox_host_linux.cc:41 … shutdown: Operation not permitted (1)`. No browser or native-device UI flow was verified. |
| `scripts/check_scope.py --owner social --base origin/main` with the exact task files declared | Reported `changed paths: 20` and flagged only the pre-existing untracked assignment prompt as shared. The prompt is an input and was left untouched. |

Logs are under `.cache/avatar-body-sets/` in this worktree.

## Claude asset integration

Both checked-in GLBs have **0 of 14** new mesh names. Confirm that both exports and the manifest carry the five hair meshes, five garment meshes and four accessory meshes specified by the assignment. The renderer expects `Hair` for hair tint. The catalog tints `SpecialCoat` on the three jackets and coats, `SpecialRobe` and `SpecialSash` on the robe, `SpecialCloth` and `SpecialTrim` on the knight dress, `SpecialCloth` on both face accessories, and `SpecialMetal` on both back/waist accessories. Preserve authored detail colours on other materials. Confirm the coat layers and robe footwear in the final render.

Render the canonical `hair_<id>` and `item_<id>` PNGs and register them in the generated icon map. Accessory jobs need explicit handling in the partner's icon pipeline. The UI picks up registered icons automatically. Check the five presets on their intended bodies and any standalone accessory fit on both bodies.

## Security and privacy

Catalog validation runs on authenticated owner writes. Existing revision checks, progression unlock rules, profile/lobby access and exact-height redaction still apply. Legendary is wardrobe metadata for these free presets. The progression collection derives its rarity and unlock labels from its own rules.

## PR draft

**Title** Filter Avatar Studio by body and add five Special outfits

**Body** Filter pickers and Randomize by body set. Enable validated accessories, add five Special presets and preserve v7 outfit codes alongside the extended format. Existing saves read in place. See the handoff for verification, sandbox limitations and the pending asset integration.
