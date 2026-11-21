# AVATAR-HAIR-BLENDER Handoff

**Owner and agent** Codex  
**Branch and base** `feature/blender-pipeline` at `f4c243d` (`origin/main`), on top of the worktree's BLENDER-01 bake  
**Date** 2026-11-21  
**Approval** [Leader's direct assignment](../agent-prompts/CODEX-AVATAR-HAIR-BLENDER.md)  
**Status** Implemented and reviewed in the browser. One client catalog assertion needs an update in a follow-up.

## Assets and generator

The bake uses a fitted scalp underlayer, back and side locks, and individual front locks. Each
lock follows a head-relative spline resampled by arc length. Blender's vector operations transport
a twelve-sided lens section along the curve. The profile broadens from the root and rolls toward
a single pointed tip. Blender builds and validates the mesh and generates the UV corner data.
The measured head surface and padded side rays give the locks clearance around the jaw and ears.

The UV seam runs along one edge of each lock. The vertical coordinate samples the existing Hair
atlas's grayscale ramp to encode darker roots, a narrow curved highlight across the dome, and soft
edge falloff. Avatar Studio's toon material multiplies that texture by the selected hair color.
Short locks use the head joint. Draping locks transition through the existing head, neck, chest
and spine joints. The writer generates the existing three morph targets for the new vertices.
[Blender Mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html),
[Three.js MeshToonMaterial](https://threejs.org/docs/pages/MeshToonMaterial.html),
[glTF 2.0 skinning and materials](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html).

| Style | Parameters | Triangles per body, before → after |
| --- | --- | ---: |
| `short` | Low crown, eight staggered fringe locks, two short crown accents | 5,676 → 23,352 |
| `messy` | Higher crown, nine split-fringe locks, jagged nape, five directional accents | 5,856 → 29,112 |
| `bob` | Two rounded layers with inward-curving tips at the jaw, eight fringe locks | 8,576 → 32,952 |
| `long` | Two staggered back layers, paired face-framing sections, tips about 7 cm below armpit height | 8,976 → 36,792 |
| `twintails` | Nine skinned locks per tail, staggered lengths, existing tie mesh and material | 10,816 → 38,392 |
| `black_swordsman` | Nine asymmetrical fringe locks with slight eye overlap, four crown and side spikes | 5,676 → 28,152 |
| `knight_long` | Back layers to mid-back, two layered face-framing locks, three interlaced braid strands | New → 47,160 |
| `swept_spiky` | Short nape, eight fringe locks swept to one side, five broad accents | New → 26,232 |

| Body | Asset triangles, BLENDER-01 → hair bake | Final bytes |
| --- | ---: | ---: |
| Boy | 237,988 → 454,556 | 17,914,756 |
| Girl | 232,146 → 448,714 | 17,684,980 |

The build, finish and comparison budget is now **40,000,000 bytes and 900,000 triangles per GLB**.
The manifest records the final GLBs and their hashes. The six other hair styles keep their
original meshes. Existing non-hair payloads, including BLENDER-01 garment geometry, pass through
the hair stage byte for byte. The comparison verifies the existing material assignments, joint
layout, inverse binds, clip data, and morph defaults. The only appended nodes are the two hidden
hair meshes bound to the same skin.

## Changed files and contracts

- `scripts/avatar/blender/hair_{locks,styles,settings}.py` and `finish_hair.py` implement the bake.
- `scripts/avatar/{build,finish,compare_glb}.py` integrate the stage, publish the manifest and check its scope.
- `backend/app/modules/club/avatar_catalog.py` appends Braided long and Swept spikes for both bodies.
- `backend/tests/test_avatar_v3.py` checks the appended catalog order, icon files and outfit-code round trips.
- `apps/client/assets/avatar/` contains both GLBs, the manifest and two 256 px hair icons.

The wardrobe response adds two catalog entries. Existing IDs, order, outfit-code layouts and
database storage are compatible. No migration, runtime dependency or account data is involved.
Avatar Studio uses registered fallback icon images for both entries. Their dedicated PNGs ship
with the assets. The generated icon registry is outside the brief's allowed files.

## Renders and checks

- [Before/after sheet](../../.cache/blender-hair/compare.png) covers both bodies, front and three-quarter, Idle and Wave. The two original styles have after panels.
- [Avatar Studio, Braided long](../../.cache/blender-hair/in-app.png) and [Avatar Studio, Swept spikes](../../.cache/blender-hair/in-app-swept.png) were captured in exported Expo web with both GLB requests returning HTTP 200. Playwright switched body, changed hair color, posed and rotated the avatar, and saved the braided style through disposable FastAPI/SQLite.
- [Three.js turnaround](../../.cache/blender-hair/three-preview.png) was captured with `node scripts/avatar/render_preview.mjs`. The rear panel shows the crown braid and the staggered ends.
- Blender's triangle intersection check found zero hair/body intersections across 160 checks. It sampled Idle at frame zero and Wave at nine evenly spaced points for each style and body. The browser renders show the intended slight eye overlap on Swordsman fringe.
- `compare_glb.py` passed on both shipped GLBs against the saved BLENDER-01 assets. It also accepted the full garment-and-hair transition from the original GLBs.
- A clean source build followed by both Blender stages reproduced the shipped GLBs and manifest byte for byte. Re-running `finish.py` on the shipped GLBs reported both already finished. The comparison rejected an altered Body accessor in a negative check.
- The requested avatar Python suite passed **237 tests** with `PYTHONPATH=backend`. The full backend suite passed **757 tests**. Both emitted a Starlette/AnyIO deprecation warning.
- Client `npm test` ran all **144 tests**. **143 passed** and **1 failed**. [The body style list assertion](../../apps/client/tests/avatar-studio-catalog.test.mjs#L167) still expects five Girl styles. The two appended shared styles appear in that list as intended. The test is outside the brief's allowed files.
- Client typecheck and Expo web export passed. Client lint reported zero errors and 27 warnings. Ruff passed on the stage scripts and the updated backend test. The browser reported Three.js's Clock deprecation warning.
- Native devices, load time and memory on a phone, Cheer, Sit, and extreme morph slider settings were outside this review.

## Rebuild

Use the project Python environment and Blender 5.3.0. The source flag gives a baseline for
comparison. The default build runs the hair stage, and the finish driver applies whichever
Blender passes are missing. To reproduce the shipped garment-then-hair order:

```sh
.venv/bin/python scripts/avatar/build.py --source --out .cache/blender-hair/rebuild
.venv/bin/python scripts/avatar/finish.py --assets .cache/blender-hair/rebuild
```

The [scope check against `origin/main`](../../.cache/blender-hair/scope.log) flagged only the three
pre-existing untracked task briefs. This task touched only its allowed files and local review artifacts.

## PR draft

**Bake layered avatar hair in Blender**

Rebuilds six hairstyles and adds Braided long and Swept spikes for both avatar
bodies. Includes baked tintable highlights, the existing rig, validated finished
assets, large-asset budgets and Idle/Wave comparison renders. The client catalog
assertion and generated icon registry need follow-up outside this task's scope.
