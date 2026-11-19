# CODEX-AVATAR-SPECIAL-HAIR handoff

**Owner:** Shared Avatar  
**AI agent:** Codex  
**Branch:** `agent/codex-hair`  
**Date:** 2026-11-19  
**Status:** Ready for review  
**Scope and approval:** Leader’s [direct assignment](../agent-prompts/CODEX-AVATAR-SPECIAL-HAIR.md) on base `702c567d`.

## Meshes

Each style builds on both bodies and is hidden by default.

| Mesh | Design | Triangles per body |
|---|---|---:|
| `Hair_sorcerer` | Tall spikes sweep up and back from a short hairline, with three loose forehead locks above the blindfold. | 5,640 |
| `Hair_curse_king` | Short, sharply pointed swept-back spikes, close sides, and an open forehead. | 4,872 |
| `Hair_vessel` | Short sides with forward-rising crown tufts and staggered pointed fringe. | 5,768 |
| `Hair_black_swordsman` | Side-swept fringe across the brow, layered ear locks, and a longer jagged nape. | 6,824 |
| `Hair_flash_knight` | Straight waist-length back panels, blunt fringe, longer side locks, and a thin three-strand side braid. Only its small band uses `HairTie`. | 7,960 |

## Changed files

- `scripts/avatar/special_hair.py` adds the five mesh builders using the existing hair kit.
- `scripts/avatar/wardrobe.py` adds the import and calls the new builder after existing hair.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` and `bite-avatar-v3.json` are regenerated outputs. The new mesh names follow the [Special presets contract](../agent-prompts/CODEX-AVATAR-BODY-SETS.md).

## API, database, and security

The change adds only mesh names to the asset contract. It has no API, database, dependency, account, or privacy impact. The lead’s generator, writer, wardrobe, and accessory work was preserved.

## Actual checks

- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar` passed both budgets. Boy **9,710,348 bytes / 214,822 triangles**. Girl **9,232,864 bytes / 203,492 triangles**. Each has 55 meshes.
- Export inspection matched both file hashes and triangle totals to the manifest and confirmed the five hidden nodes, material groups, and per-style limits.
- Rest-geometry triangle intersection checks on both bodies found zero crossings between the five styles and the head mesh, including the ears. The Sorcerer hair also had zero crossings with the blindfold, including its knot and ends.
- `.venv/bin/python scripts/avatar/check_poses.py` passed for both bodies. The check covers body pose clearance.
- Avatar texture tests passed (46), client avatar tests passed (32), and the new module passed Ruff. Client typecheck passed. Client lint reported 0 errors and 24 warnings.
- The client suite passed 131 of 132 tests with process isolation disabled. The sandbox denied localhost binding in `real localhost HTTP round trip sends login JSON and authenticated filters`.
- Backend pytest collected 683 tests. The run stalled on `test_preferences_are_private_persistent_and_control_notifications` in the Starlette test client and timed out.
- The scope check against `origin/main` flagged only the five pre-existing paths outside this assignment’s allowlist. A comparison against the starting worktree confirmed the lead’s files were preserved and the wardrobe diff added only the import and hook.

## Renders and remaining verification

- [Boy offline turnarounds](../../.cache/CODEX-AVATAR-SPECIAL-HAIR/preview-boy.png) and [girl offline turnarounds](../../.cache/CODEX-AVATAR-SPECIAL-HAIR/preview-girl.png) show all five exported meshes at front, 34°, side, and back.
- `render_preview.mjs` could not bind its local server in the sandbox. A direct Playwright Chromium launch also failed with `Operation not permitted`. The offline renders use the exported GLBs in their neutral pose. Live Three.js rendering, on-device display, and hair clearance under animation and slider extremes were not verified.

## Draft PR description

Add five Special collection hairstyles to both avatar GLBs using the shared hair kit. All five are hidden by default and fit the per-style triangle budget. Both assets pass the full build budget and the pose check. Rest-geometry checks found zero head and blindfold crossings. Offline turnarounds are linked above for review.
