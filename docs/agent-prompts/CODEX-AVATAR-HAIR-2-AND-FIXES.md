# CODEX-AVATAR-HAIR-2-AND-FIXES — Hair pass 2, revert the relaxed fit, fix current failures

**Owner:** Codex. Leader decisions on 2026-11-21, after reviewing `.cache/blender-hair/compare.png` and `.cache/blender-fit/compare.png`:
- "Keep going on the hair."
- "For the clothes I like the *before* version better; use that."
- "Fix the existing bugs."

**Branch:** `feature/blender-pipeline` (this worktree). Do not commit, push or merge.

## 1. Revert the relaxed fit, keep the 3 new items
- Existing garments go back to their pre-fit shape: the BLENDER-01 finishing state, i.e. the "Before" columns of `.cache/blender-fit/compare.png`.
  - Disable or remove the fit stage (`fit_settings`, `garment_fit`, `finish_fit` or their call in `finish.py`) for existing garments.
- **Keep** the NTHU puffer, bubble-tea beanie and chef apron exactly as they are, and keep the hair from the hair pass.
- Prove it with `compare_glb.py` or a byte comparison. Existing garment primitives must equal the BLENDER-01 output; only hair and the 3 new items differ from it.

## 2. Hair pass 2 — reach "anime game quality"
Problems in the current pass (lead review):
- **Long** and **Braided long** look thin and stringy: separate ropes with gaps and no mass.
- The back of the head and the nape look empty.
- The highlight band (angel ring) is barely visible.
- Overall volume is lower than before.

Target: full, voluminous anime hair where locks are **visible as shapes on a solid mass**, not ropes.
- Add an **inner volume shell (cap + back mass)** under the locks for every style, so no scalp or background shows through and the silhouette is as full as the old version or fuller.
  - Locks sit on top of and overlap the shell.
- **More and wider locks.** Lock width at the root about 1.5–2× the current one, with heavy overlap (each lock covers ~30–40% of its neighbours). The tips taper only in the last third.
  - Long styles: 3 depth layers (under, mid, top) down the back, with layered, staggered ends.
- **Bangs:** 5–9 clumps with 2–3 small gaps, a slight forward curl and sharp tips. Side locks framing the face are thicker at the root.
- **Angel ring:**
  - a clearly visible lighter band across the crown and upper back, following head curvature, about 15% lighter than the tint;
  - plus a darker root-to-mid gradient.
  - It must be visible in the **in-app three.js render** (`render_preview.mjs` / Studio), not only in Blender. Use whatever the current hair material path supports: texture or vertex colour. If it needs a client shader change, stop and propose it.
- Same ids, mesh names and material names; same joints. No clipping in Idle, Wave or Cheer.
- Restyle all 8 hair styles with this pass: `short`, `messy` (wolf cut), `bob`, `long`, `twintails`, `black_swordsman`, `knight_long` (Braided long), `swept_spiky`.

## 3. Icon registry (the codec and client-test fixes moved to Sonnet: BRIEF-OUTFIT-CODEC-01)
- Make sure the generated icon registry includes the new PNGs (`hair_knight_long`, `hair_swept_spiky`, `item_nthu_puffer`, `item_bubble_tea_beanie`, `item_chef_apron`), so Studio does not use fallback icons. Regenerate `apps/client/src/avatar/icons.generated.ts` the way the existing renderer does.
- **Do not edit** `backend/app/modules/club/outfits.py`, `backend/tests/test_outfits*.py` or `apps/client/tests/*`. A Sonnet agent fixes those in this same worktree at the same time. Backend outfit tests may fail until it finishes; report that, do not fix it.

## Acceptance
- `.cache/blender-hair-2/compare.png`: old vs pass-1 vs pass-2 for all 8 styles, boy and girl, front + 3/4, Idle + Wave.
- `.cache/blender-hair-2/in-app.png`: Studio with the angel ring visible.
- All of these green, with counts in the handoff:
  - `.venv/bin/python -m pytest -q backend/tests`
  - `.venv/bin/python -m pytest -q scripts/avatar`
  - `cd apps/client && PATH=<repo>/.venv/bin:$PATH npm test && npx tsc --noEmit`
- GLB limits: 40 MB / 900k triangles.

## Allowed files
- `scripts/avatar/**`, `apps/client/assets/avatar/**`, `apps/client/src/avatar/icons.generated.ts`
- `backend/app/modules/club/avatar_catalog.py`
- `backend/tests/test_avatar*.py`
- `docs/handoffs/AVATAR-HAIR-2-AND-FIXES.md` (new)

## Stop if
- The angel ring needs a client renderer change.
