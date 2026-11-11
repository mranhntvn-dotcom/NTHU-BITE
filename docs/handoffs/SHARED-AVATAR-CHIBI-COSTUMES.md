# SHARED-AVATAR-CHIBI-COSTUMES Handoff — big-head chibi figure and costume line

**Owner:** Shared avatar (Social / Together readers)
**AI agent used (if any):** Claude (model, hair, face, costumes, catalog, codes); Codex did the parallel task SHARED-PROFILE-BANNER-FOCUS
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct leader assignment, no GitHub Issue or PR created
**Date:** 2026-11-08
**Status:** Ready for Review (human visual acceptance in the running app pending)

**Owner scope / base commit:** `46b1f797614ab04d966f4d207de28013ec5ea970`. The workspace was already dirty; no stash, reset, checkout, commit or push was done.
**Shared changes and approval links:** The leader's direct request (restyle the avatar after `modelminiworld.jpg`, design a boys' line, build accessories). It changes these shared contracts, and each needs the affected owners' review: GLB budget, a new attachment point `tail`, the hair/accessory catalog (append-only), and outfit code v4.

## Summary (human-readable)

- The avatar is now a collectible-figure chibi about two heads tall, in the style of the reference figures. The head is ≈52% of the height and the hands and shoes are rounder. All mesh, bone, material and clip names are unchanged. The geometry is still authored in the v2 layout, and `scripts/avatar/v2_chibi.py` maps every vertex, joint and attachment per bone.
- New face texture (512², MASK): large glossy two-tone eyes, a cat "w" mouth and round blush. The feminine body has outer lashes on every expression.
- Rebuilt clay-style hair, made of teardrop locks, a crown cap and a back shell: short (with an ahoge), crop, long, bob, bun, ponytail, plus the new **spiky** and **twintails**.
- Costume accessories (17), each recolorable through its own `Acc<Name>` material, with fixed `Detail*` trims:
  - Boys' line: **Little Chef** (chef_hat, neckerchief, spatula), **Bear Buddy** (bear_hood), **Little Dino** (dino_hood, dino_tail), **Little Prince** (crown, royal_cape) and **Sailor** (sailor_hat, sailor_collar).
  - Girls' line, after the reference: bunny_hood, cat_ears + cat_tail, big_bow, fairy_wings, flower_crown, and riding_hood (pairs with royal_cape).
- Client rule: under any hat or hood, spiky hair is shown as short; under a hood, a bun is shown as a bob.
- Review renders: `design/avatar-chibi/{costume-sets,hair,poses}.png`.

## Changed files

- `scripts/avatar/v2_chibi.py` (new): per-bone proportion map.
- `scripts/avatar/v2_hair.py` (new): hair styles and the strand/lobe helpers.
- `scripts/avatar/v2_costumes.py` (new): 17 costume accessories, `Detail*` colors and `att_tail`.
- `scripts/avatar/v2_character.py`: applies the map, the new hair, a larger face decal, the morph deltas in chibi space and `att_tail`.
- `scripts/avatar/v2_writer.py`: new face texture, chest rise taken from the joints, gentler Cheer, garment weights in chibi space, accessor sharing (−27% bytes) and costume materials.
- `scripts/avatar/v2_accessories.py`, `v2_icons.py`, `v2_generate.py`: append costumes and icons; budget raised to 6 MB / 34k triangles.
- `scripts/avatar/v2_validation.py`, `v2_accessory_validation.py`, `scripts/check_character_asset.py`, `scripts/test_avatar_asset.py`: thresholds re-expressed for the chibi proportions, plus the new meshes, materials and icons.
- `apps/client/assets/avatar/*` and `apps/client/src/avatar/icons.generated.ts`: regenerated.
- `apps/client/src/avatar/look.ts` (meshes, hat/hood hair swap), `AvatarCanvas.tsx` (framings), `AvatarStudio.tsx` (Tail label), `src/api/character.ts` (`tail` point).
- `backend/app/modules/club/avatar_catalog.py`: hair styles, the `tail` point and 17 accessories, all appended.
- `backend/app/modules/club/outfits.py`: outfit code v4 (5-bit accessory index, same 39 characters); v2 and v3 codes still decode.
- `backend/tests/test_avatar_accessories.py`, `test_avatar_v1.py`, `test_avatar_v2.py`: updated counts, plus v3-fixture, costume round-trip and tail-exclusivity tests.
- `docs/API.md` and `docs/features/SHARED-AVATAR-V2.md`: contract updates.
- `design/avatar-chibi/*.png`: review renders.

## API / schema / shared-contract impact

- No DB migration. The catalog is append-only: 8 hair styles, 7 points and 23 accessories.
- New outfit codes are v4. Older v2 and v3 codes decode unchanged.
- Hair style codes use 3 bits, and 8 styles now fill them. The next new hair style needs code v5.
- GLB budget: ≤ 6 MB and ≤ 34k triangles per body. Current size is ≈4.75 MB and 32.6k triangles.
- Sit keeps the 0.40 m seat contract. The chibi's feet dangle above the floor.

## Actual tests and results

- `.venv/bin/python -m pytest -q` in `backend/`: 464 passed.
- `.venv/bin/python -m pytest scripts/test_avatar_asset.py -q`: 46 passed.
- `scripts/check_character_asset.py` on both GLBs: passed.
- `apps/client`: `npx tsc --noEmit` passed, `npm run lint` passed, and `node --test tests/*.mjs` gave 69 passed.
- Visual check: headless three.js renders with the app's toon materials. The running Expo app was **not** run.

## Known problems / incomplete criteria

- Validator tolerances were re-derived for the new proportions. The male/female jaw-width ratio check dropped from 1.20 to 1.05, because the chibi face is intentionally rounder.
- The cape is single-layer plus a lining. Arms can touch its side edges in some poses.
- Eye color is baked into the face texture and cannot be customised yet.
- The lobby (Sit) has not been checked in the app with the dangling feet or with tails on chairs.

## Integration notes and next agent instructions

- Regenerate assets with `python3 scripts/avatar/generate_avatar.py --out apps/client/assets/avatar --force --icons-module apps/client/src/avatar/icons.generated.ts`.
- Add costumes in `v2_costumes.py`. Then register each one in `v2_accessory_validation.ACCESSORIES`, `v2_icons.ITEM_MESHES`, `check_character_asset` icons, `look.ts` `MESHES` and the backend `ACCESSORIES`, appending only.

## Security/privacy notes

There is no new user data. The assets are original procedural Python art with no external models or textures.
