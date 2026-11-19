# CODEX-AVATAR-SWORDSMAN-REF — Black Swordsman after the team design sheet

**Owner:** Codex (gpt-6.2-sol, high). Direct leader request 2026-11-19: "do the Black Swordsman first, following the design sheet in Refs".
**Base:** branch `feature/avatar-hair-outfit-redo` at `e1fb2c9` (rebuilt hair and outfits). **Tree:** only your worktree. Do not commit, push or merge.
**References:**
- `Refs/Kirito Character Design Sheet.png` (team sheet, attached). Use it for shapes and colours only.
- `.cache/refs/kirito.glb`: a single static mesh from Tripo, with no rig and no UVs worth keeping. Render it for silhouette and proportion comparison only. **Do not import or copy its geometry.** All delivered geometry comes from the BITE Python generator on the existing BITE body and rig, as with Lightning Knight.
- **Names:** code and UI use only "Black Swordsman" / `black_swordsman`. No character or franchise names and no logos.
- **Style:** translate the sheet into the BITE chibi proportions (Play Together style, `Refs/New1.png`). Keep it cute, rounded and chunky; it is not a realistic adult figure.

## Current state (attached render `4-sword.png`, on the base branch)
- **Hair:** black layered fringe. Decent, but too round and bowl-like compared with the sheet.
- **Coat:** knee-length with a belt and a diagonal strap.
- **Boots:** generic black (`Shoes_boots`).
- **Sword:** on the back with a white blade showing.

## Target, from the sheet
1. **Hair (`Hair_black_swordsman`, `scripts/avatar/special_hair.py`):**
   - Black, messy, spiky and layered, with medium volume and a slightly tousled crown with 1–2 small tufts.
   - **Fringe:** long pointed strands that fall between and over the eyes, with a few strands down to the cheekbones. The centre strands hang over the nose bridge without hiding the eyes completely. The silhouette is uneven and jagged-pointed, unlike the current even bowl edge.
   - **Sides:** pointed locks over the top of the ears down to jaw level.
   - **Back:** layered pointed spikes down to the nape.
   - Keep the chunky rounded-tip clump language from the redo. The tips here are sharper, but every tip still needs thickness, with no paper blades.
2. **Coat (`Outer_black_coat`, `scripts/avatar/special.py`):**
   - Black and **ankle-length**.
   - Fitted down to the waist, then opening into two wide flared front panels. The coat is open from the waist down, so the trousers show between the panels.
   - High stand collar, open at the front and flaring up behind the neck.
   - Long sleeves with grey cuff piping.
   - **Silver-grey piping** (`SpecialTrim`) along all front edges and the hem, plus a second parallel line on each front panel.
   - Chest pocket on the left with grey piping.
   - **Round grey metal pauldron disc** (`SpecialMetal`) on the left shoulder.
   - Two short diagonal waist tabs or straps hanging from the belt line.
3. **Harness:**
   - A **grey three-lobed metal ring** (a triskelion-like plate, `SpecialMetal`) on the right chest.
   - Dark straps run from it over the right shoulder, diagonally across to the left hip, and around the back to the scabbard.
   - Replace the current flat strap and small buckle.
4. **Under layers:**
   - Black inner shirt with a small stand collar (`Top_tee` is fine; just make sure the coat collar sits over it).
   - A black belt with a **rectangular grey buckle**.
   - Straight black trousers.
5. **Gloves:** black **fingerless gloves**. If a new mesh is needed, add it as part of the Black Swordsman outfit, for example inside `Outer_black_coat` on the hand and forearm bones, so no new slot is needed. Keep the fingers skin-coloured.
6. **Boots:**
   - New `Shoes_swordsman_boots`: chunky black mid-calf boots with **grey metal bands** at the top and around the ankle, plus a thick sole.
   - Add it to the catalog as a new shoes item `swordsman_boots`, collection `special`, body set boy, **append-only**.
   - The Black Swordsman preset uses it.
7. **Sword (`Acc_black_sword`):**
   - Black one-handed sword in a black scabbard on the back.
   - The hilt shows over the right shoulder and the scabbard tip points to the left hip.
   - No white blade is visible while sheathed.
8. **Face:** keep `Face_black_swordsman`. Eyes stay dark grey/black, as on the sheet.

## Constraints
- Each GLB ≤ 10,000,000 bytes and ≤ 260,000 triangles. The current boy is 218,884 and the girl 211,928; spend at most **+15,000 per body**.
- No z-fighting: layered parts sit at least 2.5 mm apart.
- No clipping in Idle, Wave, Cheer or Sit. The long coat panels must not pass through the legs; Sit may splay them outward. `check_poses.py` passes.
- Mesh and material names, catalog IDs and order are unchanged except the append-only `swordsman_boots` item. Old outfit codes still decode.

## Allowed files
- `scripts/avatar/special.py`
- `scripts/avatar/special_hair.py` (`style_black_swordsman` only)
- `scripts/avatar/wardrobe.py` (registering the new mesh)
- `apps/client/assets/avatar/*` (build output)
- `backend/app/modules/club/avatar_catalog.py` (new item and preset)
- `backend/tests/` (avatar tests)
- `apps/client/src/avatar/**` (only if needed)
- `apps/client/tests/avatar-*.test.mjs`
- `docs/API.md` (avatar section)
- `docs/handoffs/CODEX-AVATAR-SWORDSMAN-REF.md`

## Checks
- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`
- `.venv/bin/python scripts/avatar/check_poses.py`
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm test`
- **Renders:** save to `.cache/swordsman-ref/`:
  - front, ¾, side and back of the full preset;
  - a head close-up;
  - a side-by-side with your render of `kirito.glb`, silhouette only.

  Use colours: hair `#1B1B22`, coat `#15151A`, trim `#9EA3AD`, metal `#7C818C`. If Chromium cannot start, use your software rasteriser and say so.
- **Self-review:** compare every view with the sheet and iterate until the silhouette and the key details (long open coat, collar, pauldron, harness ring, belt buckle, boots with metal bands, gloves, hilt over the shoulder) read at phone size.

## Handoff
`docs/handoffs/CODEX-AVATAR-SWORDSMAN-REF.md`: changes, triangle and byte counts, real check output, renders, and what was not verified.
