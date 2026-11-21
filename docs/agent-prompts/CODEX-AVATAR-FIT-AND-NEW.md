# CODEX-AVATAR-FIT-AND-NEW — Relaxed garment fit + 3 new items modelled in Blender

**Owner:** Codex. Leader request 2026-11-21. **Branch:** `feature/blender-pipeline` (same worktree; run **after** CODEX-AVATAR-HAIR-BLENDER). Do not commit, push or merge.

## Part 1 — Fit (leader: "the trousers and shirts look odd; they hug the waist too much. In real life only tight or fitted styles do that")
- **Relaxed by default.** Tops, hoodies, jackets and trousers hang from the shoulders/hips with ease:
  - **tops/outer:** a straight or slightly A-line torso from the chest down; the waist is no narrower than the chest; the hem sits off the body with 1–3 cm ease; soft folds at the hem and elbows;
  - **trousers:** straight from hip to knee, no waist pinch; ease at the seat and thighs; a gentle break above the shoe; wide and cargo styles visibly roomy;
  - **skirts** start at the waist band and flare from the hips (pleated and ruffle already flare; keep them).
- **Fitted on purpose only:** `tights`, `knight_socks`, the leg warmers, `white_knight_dress` bodice, `shirt` with `tie` (slightly tailored), `blazer` (tailored, but still not wasp-waisted).
- Do it in the Blender finishing stage or the garment profile (`scripts/avatar/garments.py` `Fit`), whichever keeps skinning stable. Loose cloth must follow the hips/spine without tearing in Wave.

## Part 2 — Three new items, modelled from scratch in Blender (bpy), original designs
1. **NTHU puffer jacket** (`outer`): quilted horizontal baffles, a stand collar, a big zip, purple with a white "清華" chest print. Chunky and soft.
2. **Bubble-tea beanie** (`accessory`, hat): a knit beanie shaped like a tea cup lid, a straw-like pom on top, brown "pearl" bobbles around the cuff.
3. **Chef apron set** (`top` layer over the tee, or `outer` if the slot rules need it): a canteen-staff apron with a neck strap, a front pocket with a spoon and chopsticks sticking out, and a small "BITE" patch.

Each has 3–5 tinted colours, a best-colour icon (item-only renderer on `feature/avatar-icons`; if it is not merged in your base, render with Blender at the same framing and note it), works on boy and girl, and has a catalog entry. Leave unlock rules for the lead; mark them `Epic`.

## Acceptance
- Compare sheet `.cache/blender-fit/compare.png`: 6 existing outfits before/after fit (boy and girl, Idle and Wave) plus the 3 new items worn.
- `compare_glb.py`: only the intended garment primitives changed and new ones were added.
- Tests as in the hair brief. In-app three.js preview screenshot included.

## Allowed files
- `scripts/avatar/blender/**`, `scripts/avatar/garments.py`, `scripts/avatar/wardrobe.py`, `scripts/avatar/textures.py`, `scripts/avatar/finish.py`
- `backend/app/modules/club/avatar_catalog.py` (3 new entries), `backend/tests/test_avatar*.py`
- `apps/client/assets/avatar/*`
- `docs/handoffs/AVATAR-FIT-AND-NEW.md` (new)

## Stop if
- An accessory hat needs a new attachment joint or a client renderer change.

## Handoff
`docs/handoffs/AVATAR-FIT-AND-NEW.md`.
