# BLENDER-01 Handoff — Blender garment finishing pilot

**Owner and agent** Codex  
**Branch** `feature/blender-pipeline` at `f4c243d`  
**Date** 2026-11-20  
**Status** Ready for review  
**Scope and approval** Leader-approved direct assignment in [CODEX-BLENDER-01](../agent-prompts/CODEX-BLENDER-01.md).

## Pipeline

```text
build.py → source boy and girl GLBs → finish.py → headless Blender mesh bake
                                                     ↓
                              compare_glb.py checks → replace both GLBs
                                                     ↓
                              render_icons.mjs after both branches merge
```

Run from the worktree root with the project virtualenv and Blender 5.3.0 installed. The source copies are for comparison.

```sh
.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar
mkdir -p .cache/blender-pilot/before
cp apps/client/assets/avatar/bite-avatar-{boy,girl}.glb .cache/blender-pilot/before/
.venv/bin/python scripts/avatar/finish.py

# Lead only, after the Blender pipeline and item-only icon renderer branches merge
node scripts/avatar/render_icons.mjs
```

`finish.py` stages both results and checks them before replacing the assets. The Blender
script bakes individual primitives and repacks their accessors with the existing Python
writer. The original nodes, inverse binds, animation data, material assignments, textures,
morph names and defaults, and the payloads of untouched primitives are preserved.
Blender carries the skin influences in vertex groups and the morph deltas as mesh
attributes. The export normalizes the skin weights back to bytes.

The manifest remains byte-identical as requested. Its sizes, triangle counts and hashes
describe the **source GLBs** from `build.py`. Use the checks or measurements below for
the finished files. There are no API, database, catalog or client code changes.

## Pilot settings and measurements

All five pilots use inward Solidify. The bake retains the rim, omits the hidden inner
sheet, and applies area-and-angle weighted normals. Bevel uses two segments on the slot
listed below. The other listed slots use three Smooth iterations at strength 0.65 with
a 3 mm displacement cap. Coincident UV seams with matching skin data are joined in
Blender, and the original UVs are carried per corner. The hoodie print, buttons, laces
and all textured primitives pass through as original data.
[Solidify API](https://docs.blender.org/api/current/bpy.types.SolidifyModifier.html),
[Bevel API](https://docs.blender.org/api/current/bpy.types.BevelModifier.html),
[Weighted Normal API](https://docs.blender.org/api/current/bpy.types.WeightedNormalModifier.html),
[glTF accessors and skin attributes](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html).

| Garment | Thickness | Smooth slots | Beveled lip | Boy triangles | Girl triangles |
| --- | ---: | --- | --- | ---: | ---: |
| Hoodie | 3.5 mm | `Top` | `TopAccent` cuffs and ribbing, 1.2 mm | 5,565 → 8,091 | 4,881 → 7,507 |
| Varsity jacket | 3.0 mm | `Outer`, `OuterAccent` | `OuterRib` collar, cuffs and hem, 1.0 mm | 5,839 → 9,341 | 5,190 → 8,790 |
| Pleated skirt | 2.5 mm | — | `Bottom` lower hem, 0.8 mm | 2,496 → 3,456 | 2,496 → 3,456 |
| Sneakers | 4.0 mm | `Shoes` | `ShoesAccent` sole edges, 1.2 mm | 1,466 → 2,658 | 2,214 → 3,682 |
| Cargo pants | 3.5 mm | `Bottom` | `BottomAccent` pocket edges, 1.0 mm | 4,344 → 7,048 | 3,783 → 6,233 |

| Asset | Triangles before → after | Bytes before → after |
| --- | ---: | ---: |
| Boy | 227,104 → 237,988 | 9,451,844 → 9,916,948 |
| Girl | 221,042 → 232,146 | 9,229,532 → 9,703,572 |

Both are inside the 260,000-triangle and 10,000,000-byte caps. The finished boy asset
has 83,052 bytes of headroom.

## Comparison renders

[Contact sheet](../../.cache/blender-pilot/compare.png) at `.cache/blender-pilot/compare.png`.
It contains 40 Eevee frames using a fixed three-quarter angle and Studio-inspired
lighting. Idle uses frame zero and Wave uses 30% of the clip, as in Studio's
static preview. The comparisons show smoother sleeves and shoe uppers and deeper
garment edges. No new tearing or spikes were visible at the sampled frames. Some
source outfit overlap remains visible at shoe soles and layered trims.

```sh
/snap/bin/blender -b --factory-startup --python-exit-code 1 \
  -P scripts/avatar/blender/render_compare.py -- \
  .cache/blender-pilot/before apps/client/assets/avatar .cache/blender-pilot/views
.venv/bin/python scripts/avatar/blender/contact_sheet.py .cache/blender-pilot/views
```

## Changed files

- `scripts/avatar/finish.py` runs the bake and publishes validated assets.
- `scripts/avatar/blender/*.py` contains pilot settings, GLB accessors, the modifier bake and Eevee comparisons.
- `scripts/avatar/compare_glb.py` checks the contract, unchanged payloads, skin encoding and budgets.
- `scripts/avatar/test_finish.py` tests the checker, configuration and repacking without Blender.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` contains the finished assets.

## Checks and limits

- The source build matched both original GLBs and the manifest byte for byte. Three independent Blender 5.3.0 bakes matched each other byte for byte, and re-running the driver on the finished assets preserved those bytes. Exporting UVs via a corner attribute avoids Blender Bevel's floating-point UV island averaging. [Blender 5.3.0 bevel implementation](https://github.com/blender/blender/blob/02f0899d78e3/source/blender/bmesh/tools/bmesh_bevel.cc#L1133-L1162).
- `compare_glb.py` passed for both worktree asset paths against their saved source copies. Ruff on all new Python files, the manifest comparison and `git diff --check` passed.
- `PYTHONPATH=backend .venv/bin/python -m pytest -q backend/tests/test_avatar*.py scripts/avatar` passed all 235 tests with one Starlette/AnyIO deprecation warning.
- Client `npm test` with the project virtualenv on `PATH` passed all 144 tests.
- The scope gate against `origin/main` accepted all approved deliverables and flagged only the pre-existing untracked task brief. The brief was supplied with the worktree and was left as received.
- `.venv/bin/python scripts/avatar/check_poses.py` passed its source-rig floor-contact and hand-clearance checks. The finished garment review covered the 40 Eevee frames above.
- App runtime on a phone, continuous garment motion, Cheer, Sit, extreme slider values and other Blender releases were outside the visual review. The lead will regenerate icons after integration.

The stage uses local project art and Blender. It does not access account data, secrets, media uploads or the network.

## PR draft

**Bake softer pilot avatar garments with Blender**

Adds a local Blender bake for the hoodie, varsity jacket, pleated skirt, sneakers
and cargo pants on both body assets. Preserves the avatar contract and checks
untouched GLB payloads, skin encoding and budgets before asset replacement.
Includes deterministic bake verification and paired Idle and Wave renders.
The icon refresh is reserved for the lead after the two branches merge.
