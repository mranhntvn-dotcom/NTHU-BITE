# CODEX-AVATAR-SWORDSMAN-REF — Black Swordsman

**Owner** Shared Avatar  
**Agent** Codex  
**Branch** `agent/codex-swordsman`  
**Date** 2026-11-19  
**Status** Ready for review  
**Scope** [Direct leader assignment](../agent-prompts/CODEX-AVATAR-SWORDSMAN-REF.md). The worktree started at `c705b2d`, which adds the brief and team sheet to the named implementation baseline `e1fb2c9`. Work is uncommitted.

## Summary

- Layered black hair has two crown tufts, an asymmetric fringe with a long center lock, pointed cheek locks, and a jagged nape. The original dark-eyed face is still used.
- The coat has an ankle-length open cut, raised collar, double silver-grey front piping and hem piping, cuff piping, a left chest pocket and pauldron, a rectangular belt buckle, and two angled waist tabs. The front and rear cloth use different leg-weight blends to drape through Sit.
- The three-lobed right chest clasp anchors the harness on the coat. The back accessory shows a dark scabbard and a wrapped hilt over the right shoulder. Gloves leave the ends of the fingers visible. The preset uses the existing black tee and straight trousers with new mid-calf boots, two grey bands per boot, and thick soles.
- The exported parts are generated on the existing BITE bodies and rigs. The supplied static mesh was loaded into the render helper for the silhouette comparison.

## Changed files

- `scripts/avatar/special.py` builds the coat, clasp, harness, gloves, boots, and sheathed accessory. `scripts/avatar/special_hair.py` updates `style_black_swordsman`. `scripts/avatar/wardrobe.py` appends the boot mesh after the existing meshes.
- `apps/client/assets/avatar/bite-avatar-boy.glb`, `bite-avatar-girl.glb`, and `bite-avatar-v3.json` are regenerated.
- `backend/app/modules/club/avatar_catalog.py` appends the boy-only Special `swordsman_boots` item and updates the preset and outfit tints. `docs/API.md` records the addition.
- `backend/tests/test_avatar_v3.py` checks the append-only index and a frozen old code plus the new preset's round trip. `apps/client/tests/avatar-studio-catalog.test.mjs` checks resolved tints.

## API, schema, and privacy

The catalog addition is compatible. A saved code containing generic `boots` still decodes and re-encodes identically. New Black Swordsman codes use the existing v9 layout because the preset sets hair to custom RGB `#1B1B22`. Reapply the preset to equip the new boot item and that hair color. The boot item uses the existing Boots fallback icon. The assignment required no migration, dependency, authentication, privacy, or media change.

## Assets

| Bundle | Bytes | Triangles | Growth |
| --- | ---: | ---: | ---: |
| Boy | 9,460,100 | 227,284 | +8,400 |
| Girl | 9,237,764 | 221,222 | +9,294 |

Both meet the 10,000,000-byte, 260,000-triangle, and +15,000-triangle limits. Both preserve 58 existing mesh payloads byte for byte at the accessor level. The face, material order, rig names, morph names, and clip names were checked. [Asset verification](../../.cache/swordsman-ref/assets.log)

## Renders

[Front](../../.cache/swordsman-ref/front.png) · [¾](../../.cache/swordsman-ref/three-quarter.png) · [Side](../../.cache/swordsman-ref/side.png) · [Back](../../.cache/swordsman-ref/back.png) · [Head close-up](../../.cache/swordsman-ref/head-front.png)

[Phone-size turnaround](../../.cache/swordsman-ref/phone-review.png) · [Pose review](../../.cache/swordsman-ref/pose-review.png) · [Silhouette comparison](../../.cache/swordsman-ref/silhouette-comparison.png)

Reviewed the coat opening, collar, shoulder disc, chest clasp, buckle, gloves, boot bands, and hilt in the phone-size sheet. The side and seated views informed the scabbard fit and the coat drape. Mesa llvmpipe rendered the exported geometry, skin weights, default morphs, embedded textures, and Studio-resolved tints. Chromium launch hit the sandbox's `shutdown: Operation not permitted` restriction. [Renderer output](../../.cache/swordsman-ref/render.log) · [Chromium output](../../.cache/swordsman-ref/chromium-launch.log)

## Actual checks

| Check | Result |
| --- | --- |
| `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar` | Passed for both bodies. [Build log](../../.cache/swordsman-ref/build.log) |
| `.venv/bin/python scripts/avatar/check_poses.py` | Passed the floor and hand-to-head checks. [Pose log](../../.cache/swordsman-ref/check-poses.log) |
| Exported coat versus straight trousers and boots | Zero triangle crossings across all 36 Idle, Wave, Cheer, and Sit keyframes on the two rigs at the default body sliders. [Intersection log](../../.cache/swordsman-ref/coat-clearance.log) |
| Backend `pytest -q` | 754 passed through a worktree-local runner that uses an FD write for asyncio's internal self-wakeup. The direct invocation stalled in the sandbox. The final asset's avatar suite also passed all 47 tests through the runner. [Full suite](../../.cache/swordsman-ref/backend-compat.log) · [Avatar suite](../../.cache/swordsman-ref/backend-avatar.log) |
| Client `npm run typecheck && npm test` | Typecheck passed. 24 of 25 test files passed. The localhost HTTP test hit `listen EPERM` on `127.0.0.1`. The remaining 142 tests passed with that one test filtered out. [Client suite](../../.cache/swordsman-ref/client.log) · [Loopback failure](../../.cache/swordsman-ref/client-api.log) · [Filtered run](../../.cache/swordsman-ref/client-without-loopback.log) |
| Lint and whitespace | Ruff on the edited backend files passed. Client ESLint finished with 0 errors and 27 warnings. `git diff --check` passed. [ESLint](../../.cache/swordsman-ref/client-lint.log) |
| Scope | `origin/main` includes earlier branch work in the reported paths. The task-only scope check uses the reviewed worktree baseline and exact shared-file allowances from the brief. [Main comparison](../../.cache/swordsman-ref/scope-main.log) · [Task scope](../../.cache/swordsman-ref/scope-task.log) |

## Review limits

Native devices, Chromium Studio, loopback HTTP outside the sandbox, and exhaustive clearance measurements across all body-slider values, layer combinations, and interpolated frames were unverified.

## Hip fix

Removed the diagonal waist tabs and eased the coat opening outward below the hips. The double piping follows the new curve, and the front panel weights keep the cloth draped over the lap in Sit. The final bundles are 9,451,844 bytes and 227,104 triangles for boy and 9,229,532 bytes and 221,042 triangles for girl. All 61 other mesh payloads per bundle match the pre-fix exports. [Build](../../.cache/swordsman-ref/hip-fix/build.log) · [Asset verification](../../.cache/swordsman-ref/hip-fix/assets.log)

`check_poses.py` and the sampled front-edge profile check passed. The coat cleared the legs, straight trousers and boots across all 36 default-body keyframes. Some hand intersections remain, primarily at the boy's lap in Sit. [Pose check](../../.cache/swordsman-ref/hip-fix/check-poses.log) · [Profile check](../../.cache/swordsman-ref/hip-fix/profile.log) · [Intersection check](../../.cache/swordsman-ref/hip-fix/clearance.log)

The close-up, turnaround and Sit review use the rebuilt GLB rendered with Mesa llvmpipe. Chromium launch was blocked by the sandbox. The backend and client suites, native UI and non-default body sliders were outside this follow-up's verification. [Hip close-up](../../.cache/swordsman-ref/hip-fix/hip.png) · [Full turnaround](../../.cache/swordsman-ref/hip-fix/full.png) · [Sit](../../.cache/swordsman-ref/hip-fix/sit.png)

## PR description draft

Rebuild the Black Swordsman preset on the BITE rig with a jagged fringe, a silver-trimmed open coat, a chest harness, gloves, banded boots, and a sheathed back accessory. Append the Special boots and preserve existing outfit-code indices. Both GLBs meet the asset budgets. The pose script and default-slider coat clearance checks passed. The sandbox restricted Chromium and the client localhost test. Linked software renders cover the full turnaround, head, and seated drape.
