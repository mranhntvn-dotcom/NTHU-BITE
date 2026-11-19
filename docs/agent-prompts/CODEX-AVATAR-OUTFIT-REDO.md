# CODEX-AVATAR-OUTFIT-REDO — Make the clothes and the four boy Special outfits look finished

**Owner:** Codex (gpt-6.2-sol, high). The leader asked for this directly on 2026-11-19: "the clothes are not really good yet either; improve them in detail."
**Base:** `main` at `bf958c3`. **Tree:** use only your worktree. Do not commit, push or merge. Another Codex session is redoing the hair in parallel (`CODEX-AVATAR-HAIR-REDO`). Do not edit `hair.py`, `special_hair.py` or any hair or face code.

## Target look (attached images)
- `Refs/New1.png` and `Refs/New2.png` show Play Together-style chibi clothes:
  - soft and thick, with rounded edges and visible thickness at hems, collars and cuffs;
  - a few big readable details: seams, pockets, zips, buttons, trims;
  - gentle volume, with no boxy flat panels and no paper-thin sheets.
- Colours are mostly solid, with accent trims that read clearly at phone size.

## What is wrong now (attached current renders)
**Problems in every outfit:**
1. **Shoe artifacts:** the `Shoes_boots` and `Shoes_sneakers` toes show white and black blotches. A sole or toe layer z-fights or leaks through the upper; see the bottom of `p-sorcerer.png`, `p-sword.png` and `p-vessel.png`. Fix the geometry. Separate the layers by at least 2.5 mm, as the trims already do (`extra=.0025`), or merge them.
2. **Grey trouser cuffs:** `Bottom_straight` ends in a thick grey rolled cuff that does not match the trousers. Make the cuff the trouser colour (same material) with a slim turned-up hem, or drop it.
3. **Flat panels:** coats and jackets are single flat colour panels with almost no structure.
   - Add a few readable construction details per garment: a placket or zip line, side seams, pocket flaps, and rolled or ribbed cuffs.
   - Give edges real thickness.
   - Keep them as geometry or trim strips using the existing accent materials (`OuterAccent`, `OuterTrim`, `SpecialTrim`, `Button`, `DetailDark`, `DetailWhite`).

**Per preset, all `boy`, original names only:**
- **Blindfold Sorcerer** (`Outer_sorcerer` + `Top_tee` + `Bottom_straight` + `Shoes_boots` + `Acc_blindfold`):
  - The jacket is a dark-navy high-collar school-uniform jacket. The collar stands up to just under the chin. A thin hidden zip runs down the centre front. The jacket ends mid-thigh with a slight flare.
  - Sleeves are fairly wide, with folded cuffs in the jacket colour.
  - Trousers are loose and straight, with no grey cuffs. Shoes are plain black.
  - The blindfold is currently a thick white bandage. Make it a slim black band, about 30 mm tall, over the eyes, wrapping the head with a small knot at the back. Keep the mesh name; it may need a new tint default in the catalog.
- **Curse King** (`Dress_curse_robe` + `Shoes_loafers`):
  - A white kimono-style robe with a crossed collar (left over right) and a thin black collar edge. Remove the black block collar at the neck.
  - Sleeves are wide but less extreme; the current bell flare is too big.
  - A narrower dark obi sash with a small knot at the front side.
  - The robe falls loose to the ankles with a slight split at the front. Use simple dark sandals or the existing loafers.
- **Rookie Sorcerer** (`Outer_vessel` + `Top_tee` + `Bottom_straight` + `Shoes_sneakers`):
  - The same navy high-collar uniform jacket, but waist-length, with gold buttons.
  - A red hoodie hood shows behind the collar as a real hood shape lying on the back. Replace the current big pink inflatable ring around the neck and the pink back panel.
  - Navy trousers. Red sneakers with clean white soles.
- **Black Swordsman** (`Outer_black_coat` + `Top_tee` + `Bottom_straight` + `Shoes_boots` + `Acc_black_sword`):
  - A long black coat to the knees with a stand collar.
  - Thinner silver-grey trim along the front edges and hem.
  - Slightly fitted at the waist, then flaring, with a belt.
  - The sword sits on the back with a visible diagonal strap across the chest.
  - Black boots with no artifacts.

**Base wardrobe:** improve the shared garments the presets and normal users wear, without renaming meshes: `Top_tee`, `Top_shirt`, `Top_hoodie`, `Outer_blazer`, `Outer_varsity`, `Bottom_wide`, `Bottom_straight`, `Bottom_cargo`, `Shoes_*`.
- Give each one 2–4 readable details in the reference spirit:
  - hoodie: drawstrings, kangaroo pocket, ribbed cuffs;
  - varsity: ribbed collar and cuffs, contrast sleeves already tinted;
  - cargo: side pockets;
  - sneakers: thick white sole and laces.
- Keep the current tint and material slots so saved looks and the Studio colour pickers keep working.
- Lightning Knight (girl) was finished against `Refs/Asuna.png`. Leave its look as it is; only shared garment fixes may touch it.

## Technical constraints
- Reuse the garment helpers in `scripts/avatar/garments.py` (`shell`, `skirt`, `hem_tube`, `tube`, grid helpers) and in `scripts/avatar/special.py` (`box`, `stand_collar`, `big_hood`, `front_seam`, `open_skirt`, …).
- Rules for layers and fit:
  - no z-fighting: layered parts sit at least 2.5 mm off the surface beneath;
  - no clipping in the Idle, Wave, Cheer or Sit poses;
  - garments follow the existing skin weights.
- Mesh names, material names, catalog IDs and catalog order do not change. Append only if you truly need a new item.
- **Budgets:**
  - Each GLB stays ≤ 10,000,000 bytes and ≤ 260,000 triangles.
  - Clothes may add at most **+8,000 triangles per body** over the current boy 235,655 and girl 225,595, because the hair session has its own +8,000.
  - Spend triangles on silhouettes and the few big details, not on dense flat panels.
- `check_poses.py` must pass. Backend and client tests must pass, including the catalog tests if you change a default tint.

## Allowed files
- `scripts/avatar/garments.py`, `scripts/avatar/special.py`, `scripts/avatar/wardrobe.py`, `scripts/avatar/build.py` (budgets untouched)
- `apps/client/assets/avatar/*` (build output)
- `backend/app/modules/club/avatar_catalog.py` (default tints only)
- `backend/tests/` (avatar tests)
- `apps/client/src/avatar/**` (only if needed)
- `apps/client/tests/avatar-*.test.mjs`
- `docs/handoffs/CODEX-AVATAR-OUTFIT-REDO.md`

## Checks
- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`
- `.venv/bin/python scripts/avatar/check_poses.py`
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm test`
- **Renders:** use `node scripts/avatar/render_preview.mjs`. Save to `.cache/outfit-redo/` front, ¾ and back renders of the four boy presets, plus one base-wardrobe sampler (hoodie + cargo + sneakers, varsity + wide + hightops, shirt + blazer + straight + loafers). Use these colours:

  | Preset | Colours |
  |---|---|
  | Blindfold Sorcerer | coat `#1E2340`, trousers and shoes `#1B1B22` |
  | Curse King | robe `#F2EEE6` |
  | Rookie Sorcerer | navy `#1E2340`, sneakers `#A63D4D` |
  | Black Swordsman | coat `#15151A` |

  If Chromium cannot start, use your software rasteriser and say so.
- **Self-review:** compare with the reference sheets and iterate until each outfit reads as a finished game item at phone size.

## Handoff
`docs/handoffs/CODEX-AVATAR-OUTFIT-REDO.md`: per-garment changes, triangle and byte counts, real check output, render paths, and what was not verified.
