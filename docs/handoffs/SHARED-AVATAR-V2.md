# SHARED-AVATAR-V2 — chibi avatar, layered clothing, outfit codes, seated lobby (client + integration)

**Owner:** Coordinated Social/Together; lead Claude Code. Python half by Codex `gpt-6.1-sol`
high: [SHARED-AVATAR-V2-PY](SHARED-AVATAR-V2-PY.md).
**Branch:** existing `feature/accounts-together-reform`; direct leader assignment, no Issue ID
**Date:** 2026-11-08
**Status:** Automated verification passed; device/human review pending

Contract: [SHARED-AVATAR-V2](../features/SHARED-AVATAR-V2.md). Decision in `DECISIONS.md`.
No commit, push, PR or merge.

## Client summary

- `src/api/character.ts`: v2 types and outfits API (list/save/delete/decode).
- `src/avatar/look.ts`: body-type look, layering top < bottom < dress < outer, print on the
  outermost printed layer, contrast-aware lettering, garment-toned pockets.
- `AvatarFigure`: per-body-type GLB, toon ramp materials, outline hulls follow visibility,
  contact shadow, Idle/Wave/Cheer/Sit, skeleton reset between poses.
- `AvatarCanvas`: camera rig with body/face/legs framings; Studio zooms per category.
- `AvatarStudio`: Body · Face & hair · Tops · Bottoms · Dresses · Outerwear · Shoes ·
  Accessories (coming soon) · Outfits; generated icon cards; Random; dress ↔ top/bottom rules;
  3 outfit slots with codes, Wear/Replace/Delete, "Try a code"; revision refresh after outfit writes.
- `LobbyStage`: chairs around a round table, seated avatars facing it, projected name tags
  ("You" highlighted, ✓ when checked in), host crown, translucent empty chairs.
- `PaperDoll`: chibi 2D fallback for v2 meshes. Profile outfit summary uses `clothing`.
- `backend/tests/test_table_profile.py`: applied Codex's 3-assertion v1→v2 patch (lead approval).

## Actual checks (Python 3.13.15 /tmp venv, Node 24.20.0)

| Check | Result |
| --- | --- |
| `pytest backend/tests -q` | 419 passed, 1 upstream warning |
| `pytest scripts/test_avatar_asset.py` | 31 passed |
| `ruff check backend/app backend/tests scripts/avatar` | clean |
| `tsc --noEmit`, `eslint app src`, `npm test` | clean, 63/63 |
| `node e2e/export-test.mjs` + `node e2e/avatar-lobby.mjs` | 7/7 gates |

Screenshots: `.cache/avatar-lobby/browser/` (studio, studio-face, studio-outfits, lobby).

**Not run this round:** `club.mjs`, `table-profile-acceptance.mjs`, `profile-banner.mjs`
re-runs after v2, native iOS/Android, full-motion runs, real devices.

## Known issues

- Resolved later the same day: obsolete robot e2e and v1/robot assets deleted; accessories
  and body-type icons delegated to Codex (see follow-up and SHARED-AVATAR-ACCESSORIES-PY).

## Follow-up (same day, leader requests)

- **Hot-reload crashes fixed.** Stale v1 state kept across a dev reload crashed Profile
  (`c is undefined`, then `catalog.faces is undefined`). `normalizeAppearance` (API layer,
  `resolveLook`, Profile state) turns v1/robot/garbage into the v2 default; `isV2Catalog` drops a
  non-v2 catalog and refetches once. Unit tests: `tests/avatar-normalize.test.mjs`.
- **Banner upload 10 MB** (leader): banner-only decoded 10 MB / request 14 MB on the exact
  `PUT /api/v1/club/banner` path; avatar/post uploads keep 5 MB / 7 MB. `save_image` gained an
  optional `max_input_bytes`. Tests: `backend/tests/test_banner_limit.py`. API.md, OpenAPI, DECISIONS.
- **Cleanup (leader: delete useless files):** removed unused `FlameStreak`, `MealCard`,
  `PhotoComposer`, `TogetherHub` components; obsolete `e2e/table-profile.mjs`; robot/v1 assets
  (`RobotExpressive.glb`, `example-still.png`, `ATTRIBUTION.md`, `provenance.json`,
  `bite-avatar-v1.glb/.json`). `check_character_asset.py` now defaults to the v2 male GLB and
  rejects non-generated models; v1 generator modules stay because v2's writer builds on them.
- **Environment:** repo-root `.venv` (Python 3.13.15, backend requirements; the old broken
  Python 3.14 `.venv` was moved to `.local/venv-py314-broken-backup`), Node 24.20.0 in
  `~/.local/opt/node-v24.20.0` linked into `~/.local/bin`. `backend/.venv` stays the Windows venv.
- **Language ratio (GitHub Linguist method, bytes):** new `.gitattributes` marks third-party
  agent skill packs (`.agents/**`) and copied prototype libraries
  (`design/prototypes/*/assets/**`) as vendored and `icons.generated.ts` as generated. Estimate
  over files that would be pushed: **Python 54.6 %**, TypeScript 27.9 %, JavaScript 14.1 %.
  Without those markings it was ~30 % (skills HTML/JS and lucide.js dominated). Margin is thin:
  keep new logic in Python.
