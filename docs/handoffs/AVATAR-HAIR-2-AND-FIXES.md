# AVATAR-HAIR-2-AND-FIXES handoff

**Owner and agent** Codex  
**Branch and scope base** `feature/blender-pipeline` / `origin/main` at `f4c243d`  
**Date** 2026-11-21  
**Status** Ready for review  
**Approval** [Leader's direct brief](../agent-prompts/CODEX-AVATAR-HAIR-2-AND-FIXES.md)

## Summary

All eight requested styles have fuller crown and nape shells, wider overlapping
locks, and tapered fringe. Long and Braided long have a continuous rear underlayer
and three staggered lock layers. The crown highlight and darker roots use the
existing tintable Hair atlas. Studio displays the baked highlight with its current
material.

The default build now runs BLENDER-01 garment finishing, hair pass 2, and the
append-only campus wardrobe stage. The relaxed fit stage was removed. On each
body, the BLENDER-01 comparison verified all existing non-hair primitives,
textures, joint and animation data. A separate payload comparison against
AVATAR-FIT-AND-NEW verified all 15 campus-item primitives per body byte for
byte. Nodes, mesh names and materials match the prior published pair.

| Asset | Bytes | Triangles |
| --- | ---: | ---: |
| Boy | 22,737,504 | 584,808 |
| Girl | 22,503,332 | 578,966 |

Both are below 40 MB and 900,000 triangles. A separate source-to-finish replay
matched both published GLBs and the manifest byte for byte. The finish driver
reported both already finished on a repeat run.

## Changed files

- `scripts/avatar/blender/hair_{locks,styles,settings}.py` and `finish_hair.py`
  generate the new geometry and UVs.
- `scripts/avatar/blender/{finish_wardrobe,compare_wardrobe,wardrobe_settings}.py`
  replace the relaxed-fit stage with the campus-item append.
- `backend/tests/test_avatar_v3.py` uses the BLENDER-01 seat and knee measurements
  for the trouser fit regression.
- `scripts/avatar/{build,finish,compare_glb,test_finish}.py` publish and verify the
  complete bake and exercise the shipped highlight UVs.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` and
  `apps/client/assets/avatar/bite-avatar-v3.json` contain the finished meshes
  and matching hashes and counts.
- `scripts/avatar/render_icons.mjs` includes the dedicated head-accessory icon.
  Its `--registry-only` mode regenerated `apps/client/src/avatar/icons.generated.ts`
  from the catalog and preserved the supplied PNG bytes.

No API, database, outfit encoding, Studio renderer or dependency changes in
this pass. The separate outfit-code work is documented in the [Sonnet
handoff](OUTFIT-CODEC-01.md).

## Review artifacts

- [Hair comparison](../../.cache/blender-hair-2/compare.png) shows both bodies
  in front and three-quarter views in Idle and Wave. The old cells for Braided
  long and Swept spikes are labeled with their introduction in pass 1.
- [Avatar Studio three-quarter view](../../.cache/blender-hair-2/in-app.png) and
  [rear view](../../.cache/blender-hair-2/in-app-back.png) show the chestnut
  Braided long tint in the exported web app.
- Blender checked 432 posed hair meshes against both bodies across nine
  samples per clip for Idle, Wave and Cheer. Zero intersections. An additional
  check of the default shirts, bottoms and tie found zero intersections.
  [Body sweep](../../.cache/blender-hair-2/collision.log) ·
  [Default clothing sweep](../../.cache/blender-hair-2/clothes-clearance.log).
- Playwright loaded both GLBs, confirmed all five dedicated PNGs decoded at
  256 pixels, selected both new styles, applied a tint and poses, rotated the
  preview, and saved Braided long through FastAPI with a disposable SQLite
  database. The browser reported Three.js's Clock deprecation warning.
  [Studio run](../../.cache/blender-hair-2/studio.log).

## Actual tests and results

- `.venv/bin/python -m pytest -q backend/tests` passed 775 tests with one
  Starlette/AnyIO deprecation warning. [Backend log](../../.cache/blender-hair-2/backend-final.log).
- `.venv/bin/python -m pytest -q scripts/avatar` passed 63 tests.
- Client `npm test` passed 144 tests. `npx tsc --noEmit` passed.
- Client lint reported 0 errors and 27 warnings. Ruff on the changed finishing
  scripts, Node syntax check, `git diff --check`, source rig pose checks, and
  Expo web export passed.
- The scope check against `origin/main` accepted the paths approved by this
  brief. Its worktree-wide result flagged the supplied briefs, historical
  handoffs and the separate outfit-code changes.
  [Scope log](../../.cache/blender-hair-2/scope.log).

## Rebuild and review

Run from the worktree root with the existing virtualenv and Blender 5.3.0.

```sh
.venv/bin/python scripts/avatar/build.py
node scripts/avatar/render_icons.mjs --registry-only
.venv/bin/python scripts/avatar/blender/compare_wardrobe.py \
  .cache/blender-hair/before/bite-avatar-boy.glb \
  apps/client/assets/avatar/bite-avatar-boy.glb
```

Repeat the comparison for `girl`. The [payload audit](../../.cache/blender-hair-2/compare_payloads.py)
also compares the campus geometry against the saved previous build.
Use `build.py` to replace a legacy relaxed-fit GLB with the restored shape.
Native devices, non-default wardrobe combinations, and extreme sliders were
outside the visual review.

The Studio smoke test used browser routing and a stdio test client over
synthetic data. No worktree server was started. The build uses local art and
has no account data or media dependency.

## PR draft

**Restore the original wardrobe silhouette and refine eight avatar hairstyles**

Bakes fuller hair with layered ends and tintable crown highlights on both
bodies. Restores the BLENDER-01 garment payloads, preserves the three campus
items, and registers their thumbnails alongside the two hair thumbnails.
Includes posed collision checks, the comparison sheet, and Studio renders.
