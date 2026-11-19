# CODEX-AVATAR-KNIGHT-REF — Finish Lightning Knight after the reference sheet

**Owner:** Codex (gpt-6.2-sol, high). Handed over by Claude on 2026-11-19 (Claude out of quota). Run **after** `CODEX-AVATAR-SPECIAL-FACES` is merged (it wires the Special faces, eyes and skin).
**Base:** branch `feature/ui-avatar-special` at `831f3d1` or later. **Tree:** only your worktree. Do not commit, push or merge.
**Reference:** `Refs/Asuna.png` (team turnaround sheet). Original names only in code/UI ("Lightning Knight").

## State (Claude, `831f3d1`)
`scripts/avatar/special.py` `dress_white_knight` (sleeveless top, high collar with red edge, chest plate + belt, detached sleeves with red bands, red pleated mini skirt with white hem, white over-skirt open at the front built by `open_skirt`, red edge + hem trims), new `legs_knight_socks` and `shoes_knight_boots`, red rapier scabbard (`acc_rapier`). `special_hair.py` `style_flash_knight` (waist-length, centre parting, crown braid `_crown_braid`, half-up tail). `faces.py` `flash_knight` (amber eyes, warm brows, `gentle` mouth). Render command:
```
node scripts/avatar/render_preview.mjs out.png girl '{"meshes":["Hair_flash_knight","Face_flash_knight","Dress_white_knight","Legs_knight_socks","Shoes_knight_boots","Acc_rapier"],"colors":{"Hair":"#F0A868","Iris":"#C27A2C","SpecialCloth":"#F4F1F4","SpecialTrim":"#C2303C","SpecialMetal":"#D4D7DE","HairTie":"#F0A868"}}' front,34,side,back 1 0.97 1600 700
```

## Part A — 3D fixes (compare every view with the sheet)
1. Over-skirt red trims are too thick: front edge trims should be one thin stripe (use 1 grid column instead of 3 in `dress_white_knight`), hem band about half its current height (lerp a 3-row band inside the last grid row). Keep the `extra=.0025` offset (no z-fighting).
2. Add a few small red crosses near the bottom front of the over-skirt like the sheet (reuse `box`), and the thin red vertical lines on the over-skirt panels if they fit the budget.
3. Hair: compare with the sheet: centre-parted fringe with long strands framing the face, braid visible from the front at the temples, hair reaching mid-thigh, smooth (not bulky) crown.
4. Budgets: each GLB ≤ 10 MB and ≤ 260k triangles (`build.py` fails loudly); `check_poses.py` passes.

## Part B — catalog wiring
1. New items: `knight_socks` (legwear, mesh `Legs_knight_socks`, tints `SpecialCloth` + `SpecialTrim` default red) and `knight_boots` (shoes, `Shoes_knight_boots`, `SpecialCloth` + `SpecialTrim`), collection `special`, body set girl, append-only.
2. Lightning Knight preset: hair colour `#F0A868` (hex), eyes `#C27A2C`, skin `tone_1`, face `flash_knight`, dress `white_knight_dress`, legwear `knight_socks`, shoes `knight_boots`, accessory `rapier` (its scabbard now uses `SpecialTrim` = red, guard `SpecialMetal`).
3. Tests updated; all suites pass.

## Allowed files
`scripts/avatar/special.py`, `scripts/avatar/special_hair.py`, `scripts/avatar/faces.py` (flash_knight only), `apps/client/assets/avatar/*` (build output), `backend/app/modules/club/**`, `backend/tests/` (avatar tests), `apps/client/src/avatar/**`, `apps/client/src/api/character.ts`, `apps/client/tests/avatar-*.test.mjs`, `docs/API.md`/`docs/SCHEMA.md` avatar sections, `docs/handoffs/CODEX-AVATAR-KNIGHT-REF.md`.

## Checks
- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar` and `.venv/bin/python scripts/avatar/check_poses.py`
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm run lint && npm test`
- Renders (if your sandbox can start Chromium; otherwise say so) saved under `.cache/knight-ref/`.

## Handoff
`docs/handoffs/CODEX-AVATAR-KNIGHT-REF.md`: changes, triangle/byte counts, real test output, renders, what was not verified.
