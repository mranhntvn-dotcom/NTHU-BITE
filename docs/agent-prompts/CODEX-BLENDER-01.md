# CODEX-BLENDER-01 — Blender (bpy) finishing stage for avatar garments: pipeline + pilot

**Owner:** Codex. Leader approved 2026-11-20: move the avatar art pipeline to Python + Blender so garments look softer and more detailed. **Branch:** `feature/blender-pipeline` (worktree given to you). Do not commit, push or merge.

## Context
- Avatar GLBs are generated in pure Python (`scripts/avatar/build.py` → `geom.py`, `garments.py`, `wardrobe.py`, `writer.py`) and written directly as GLB. There are no bevels, no subdivision and hardly any cloth thickness, so clothes look boxy and paper-thin.
- Read the earlier art briefs for the target look: `docs/agent-prompts/CODEX-AVATAR-OUTFIT-REDO.md` (Play Together-style chibi clothes: soft and thick, rounded edges, a few readable seams, pockets and trims).
- Blender **5.3.0** is installed on this Ubuntu machine as a snap: `/snap/bin/blender`. Run it headless: `blender -b --python-exit-code 1 -P <script> -- <args>`.
- The project must stay **≥50% Python**, so all Blender work is `bpy` Python scripts in the repo. No hand-made `.blend` files are required as sources.
- No paid or cloud tools.

## Goal
Add a reproducible **finishing stage**:

`build.py` GLB → `blender -b` (bpy script) → finished GLB

The finished GLB has the same contract as today, so the app, catalog, manifest and tests keep working.

## Acceptance
1. **Contract preserved.** Mesh names, material names, joint names and order, animation clip names, morph target names, skin weights and the manifest (`bite-avatar-v3.json`) are unchanged.
   - Write a checker, `scripts/avatar/compare_glb.py`, that diffs the names/joints/clips/morphs/materials of the old and new GLB and fails on any difference.
   - Stay within the existing limits `MAX_BYTES = 10_000_000`, `MAX_TRIANGLES = 260_000` (see `build.py`).
2. **Pilot garments, visibly better.** Finish these garments; everything else passes through untouched:
   - `hoodie`, `varsity`, `pleated_skirt`, `sneakers`, `cargo_pants`.
   - Techniques, applied per garment with modifiers and then applied to the mesh before export:
     - real cloth thickness (Solidify, ~2–4 mm, with the inner shell hidden or merged);
     - softened silhouettes (Subdivision level 1 where the triangle budget allows, or Bevel on hems, cuffs and collars);
     - weighted normals / auto-smooth so faces read soft.
   - Skin weights must survive the modifiers. Verify by rendering the **Idle pose and one other clip** with no tearing or spikes.
   - Keep UVs and existing textures (the NTHU print on the hoodie, the stripes).
3. **Render comparisons.** A bpy script renders before/after images (Eevee, 3/4 view, the same light as the Studio if practical) of each pilot garment worn on the boy and the girl body. Write a contact sheet to `.cache/blender-pilot/compare.png`.
4. **One command.**
   - `scripts/avatar/finish.py` runs the Blender stage on the GLBs in `apps/client/assets/avatar` and writes them back.
   - Document the exact commands, including `build.py` → `finish.py` → `render_icons.mjs`, in `docs/handoffs/BLENDER-01.md`.
   - Re-running is deterministic: the same input gives the same output bytes, or document why not.
5. Existing tests pass:
   - `.venv/bin/python -m pytest -q backend/tests/test_avatar*.py scripts/avatar`
   - `cd apps/client && PATH=<repo>/.venv/bin:$PATH npm test`
6. Do **not** regenerate icons in this task. The item-only icon renderer lives on another branch (`feature/avatar-icons`); the lead re-renders the icons after both branches merge.

## Allowed files
- `scripts/avatar/finish.py` (new, driver)
- `scripts/avatar/blender/*.py` (new, bpy code run inside Blender)
- `scripts/avatar/compare_glb.py` (new)
- `scripts/avatar/test_finish.py` (new: pure-Python tests of the checker/config, runnable without Blender)
- `apps/client/assets/avatar/bite-avatar-boy.glb`, `bite-avatar-girl.glb` (regenerated)

- `docs/handoffs/BLENDER-01.md` (new)

Do **not** change `build.py`, `garments.py`, `wardrobe.py`, the catalog or any client code. If the pilot cannot work without changes upstream, stop and propose them.

## Stop if
- Skinned export from Blender changes joint order or drops weights, and you cannot fix it inside the finishing stage.
- The triangle or byte budget is exceeded.
- Blender cannot run headless here: report the exact error.

## Handoff
`docs/handoffs/BLENDER-01.md`:
- the pipeline diagram and commands;
- per-garment settings;
- before/after triangle counts and file sizes;
- the compare image path;
- checks actually run;
- what is not verified (for example, the app on a phone).
