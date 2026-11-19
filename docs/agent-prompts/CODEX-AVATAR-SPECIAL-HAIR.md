# CODEX-AVATAR-SPECIAL-HAIR — Five special hair styles for the avatar GLBs

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19. **Lead/partner:** Claude (garments and accessories in `scripts/avatar/special.py`, already done).
**Tree:** only the worktree you were started in. Do not commit, push or merge.

## Goal
Add five original hair styles, built on both bodies (boy and girl), as meshes in the avatar GLBs. They belong to the Special collection presets (see `docs/agent-prompts/CODEX-AVATAR-BODY-SETS.md`, contract table). Original designs and names only; describe them by look, never by any existing character.

| Mesh | Look (both bodies must build; the preset uses the body in brackets) |
|---|---|
| `Hair_sorcerer` (boy) | Tall spiky hair swept **up and back** from the forehead, standing volume on the crown, short sides and nape, a few loose locks falling over the forehead. Should sit well over a blindfold band at eye level (`special.eye_y`). |
| `Hair_curse_king` (boy) | Short spiky hair **swept back** off the forehead, sharp upward tips, close at the sides (undercut feel), no fringe. |
| `Hair_vessel` (boy) | Short spiky "anime protagonist" cut: tufts pointing up and forward, a short spiky fringe, short sides. |
| `Hair_black_swordsman` (boy) | Medium-length layered hair: side-swept fringe covering the eyebrows, locks over the ears, longer jagged nape. |
| `Hair_flash_knight` (girl) | Long straight hair to the waist, straight fringe with longer face-framing side locks, a thin **side braid** tied with a small band (use `HairTie` material for the band only). |

## How (read first)
- `scripts/avatar/hair.py`: `Kit` helpers (`cap`, `hairline`, `strand`, `bang`, `lock`, `blob`, `torus`), `_ring`, `_fringe`, `ahoge`, and the seven existing styles as examples (`style_messy` for jagged layers, `style_long` / `style_twintails` for long hair and ties). Coordinates: `alpha` 0 = straight down, π = crown; `theta` 0 = face front.
- Put the new styles in a **new file** `scripts/avatar/special_hair.py` exposing `hair_meshes(body) -> [(mesh_name, [(material, surface)])]`, same shape as `hair.hair_meshes`. Reuse `Kit` and helpers from `hair.py` by import; do not edit `hair.py`.
- Hook it in `scripts/avatar/wardrobe.py` `meshes()` with one line after `out += hair_meshes(body)`: `out += special_hair.hair_meshes(body)` (plus the import). That is the only edit allowed in `wardrobe.py`.
- Materials: `Hair` (tinted by hair colour in the app) and `HairTie` only.
- Build: `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`. Budget: each GLB ≤ 10 MB and ≤ 260k triangles in total (the build fails loudly). Keep each new style ≤ 8k triangles.
- Look: `node scripts/avatar/render_preview.mjs out.png boy '{"meshes":["Hair_sorcerer","Face_cool","Outer_sorcerer","Bottom_straight","Shoes_boots","Acc_blindfold"],"colors":{"Hair":"#EDEBF2"}}' front,34,side,back 1 0.97 1600 700` (if Chromium cannot start in your sandbox, say so in the handoff; the lead will render).
- `scripts/avatar/check_poses.py` must still pass.

## Acceptance
- The five meshes exist in both GLBs, hidden by default, no hair passing through the face, ears (unless covered on purpose) or the blindfold band.
- Build passes budgets; `check_poses.py` passes.

## Allowed files
- `scripts/avatar/special_hair.py` (new), `scripts/avatar/wardrobe.py` (the one hook line + import), `apps/client/assets/avatar/*.glb`, `apps/client/assets/avatar/bite-avatar-v3.json` (build output)
- `docs/handoffs/CODEX-AVATAR-SPECIAL-HAIR.md`

## Stop if
- A style cannot stay within budget, or you need to change `hair.py`, `writer.py`, `rig.py` or `special.py`.

## Handoff
`docs/handoffs/CODEX-AVATAR-SPECIAL-HAIR.md`: what each style does, triangle counts, build output, renders made (paths), what was not verified.
