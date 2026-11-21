# CODEX-AVATAR-HAIR-BLENDER — Anime-quality hair, modelled in Blender (top priority)

**Owner:** Codex. Leader request 2026-11-21: "The thing I need most is better hair. Hair like Kirito's or Asuna's is made very well; I want that kind of model." **Branch:** `feature/blender-pipeline` (continue in the same worktree after BLENDER-01). Do not commit, push or merge.

## Target quality (describe, do not copy characters)
The look is high-end anime game/figure hair (SAO-style), not the characters' exact hairstyles. We never ship a named character's hair.
- **Clumps:**
  - hair built from **many distinct, tapered locks/clumps**, each with a rounded cross-section (lens-shaped), sharp pointed tips and slight twist;
  - layered in depth: a back layer, side layers, bangs in front;
  - gaps between bang clumps so the forehead shows through;
  - a few thin accent strands ("ahoge" optional per style).
- **Silhouette:**
  - volume on top of the head and soft overlap at the crown;
  - locks follow the skull, then fall with gravity;
  - long hair has layered ends, not one sheet.
- **Shading:**
  - a toon base with a gentle dark-to-light gradient (root darker);
  - one crisp **anisotropic-style highlight band (angel ring)** baked into a texture or done with a UV strip;
  - soft rim on the edges.
  - Must still render with the app's three.js `MeshStandard`/toon setup. Check what `apps/client/src/avatar` uses before choosing textures or vertex colours.
- **Colour:** the existing hair colour tints must still work (tint the base; the highlight stays lighter relative to it).

## Scope
1. **Budget first.** The leader decided visual quality beats size for this project.
   - Raise the GLB limits in `scripts/avatar/build.py` (`MAX_BYTES`, `MAX_TRIANGLES`) and in the finish/compare checks to **40 MB** and **900,000 triangles**.
   - Keep every other contract check. Note the change in the handoff.
2. **New hair pipeline in Blender (bpy):**
   - curve- or profile-based lock generator: a spine curve plus a width/thickness profile, a tip taper and twist;
   - placement rules per style, then conversion to mesh with clean UVs (one UV strip per lock, so the gradient and highlight run root→tip);
   - skinning to the head joint (plus neck/spine for long hair, so it does not clip in the Wave clip).
3. **Rebuild these existing styles** with the new pipeline, keeping their ids and mesh/material names (catalog unchanged):
   - `short`, `messy`, `bob`, `long`, `twintails`, `black_swordsman` (spiky dark, mid-length bangs over the eyes).
   - Then the remaining styles if time allows. Leave untouched styles on the old meshes.
4. **Two new original styles** to show off the pipeline:
   - `knight_long`: very long straight hair to mid-back, two side locks framing the face, a small braid crown;
   - `swept_spiky`: short spiky with a swept fringe.
   - Add catalog entries (`backend/app/modules/club/avatar_catalog.py`, new entries only, with icons) on both bodies.

## Acceptance
- Before/after render sheet: boy and girl, front and 3/4, Idle and Wave. Write it to `.cache/blender-hair/compare.png`. No clipping through the head or face; bangs do not cover the eyes except `black_swordsman`, where they lightly overlap.
- `compare_glb.py` passes: only the intended hair primitives changed and new ones were added; joints, clips, morphs and other meshes are untouched.
- Tests: `.venv/bin/python -m pytest -q backend/tests/test_avatar*.py scripts/avatar` and `cd apps/client && PATH=<repo>/.venv/bin:$PATH npm test`.
- The app still loads the GLB. Run `node scripts/avatar/render_preview.mjs` (or the existing preview path) and include a screenshot of the in-app three.js render, not only Blender's.

## Allowed files
- `scripts/avatar/blender/**` (new hair modules), `scripts/avatar/finish.py`, `scripts/avatar/compare_glb.py`, `scripts/avatar/build.py` (limits + hook to the new hair stage only)
- `scripts/avatar/hair.py`, `scripts/avatar/special_hair.py` (only to route styles to the new pipeline or remove dead code)
- `backend/app/modules/club/avatar_catalog.py` (two new hair entries), `backend/tests/test_avatar*.py` (extend)
- `apps/client/assets/avatar/*` (regenerated GLBs, manifest, hair icons)
- `docs/handoffs/AVATAR-HAIR-BLENDER.md` (new)

## Stop if
- The app's shader cannot show the highlight band without a client renderer change. Then propose the minimal client change and do not make it.
- Hair needs new joints.

## Handoff
`docs/handoffs/AVATAR-HAIR-BLENDER.md`: the lock generator design, per-style parameters, triangle counts, the compare sheet, the in-app screenshot, checks run, and what was not verified.
