# SHARED-AVATAR-WARDROBE-V3 Handoff

**Owner:** Shared avatar.
**Agents:**
- Claude Code: assets, validation, client and cleanup.
- Codex: backend catalog, outfit code v6 and backend tests. See [the backend handoff](SHARED-AVATAR-WARDROBE-V3-BACKEND.md).

**Date:** 2026-11-09 · **Branch:** existing `feature/accounts-together-reform`. Nothing is committed or pushed.
**Contract:** [docs/features/SHARED-AVATAR-WARDROBE-V3.md](../features/SHARED-AVATAR-WARDROBE-V3.md). The leader gave full autonomy overnight. The reference sheets are in `design/references/avatar/`.
**Status:** Implemented, bundled and tested. Human visual acceptance in the app is pending.

## Summary

### Clothing (+15, 31 in total)

Each ships a matching icon.

| Set | Pieces |
|---|---|
| Streetwear | Varsity jacket with two-tone sleeves, cargo pants, high-tops |
| School | Open blazer with lapels and buttons, shirt and red tie |
| Adventurer | Adventurer tunic with belt and pouch, boots |
| Pyjamas | Onesie with zip, plush slippers |
| Others | Pleated skirt, idol dress (ruffles and bow), sailor top (navy collar and bow), princess gown (puff sleeves and frills), striped tee, overalls (bib, straps and buttons) |

### Hair

- Existing styles cost about 22% fewer triangles (8.2k instead of 10.5k for the original 8).
- Every style is built directly in shared-head space.
- 7 new styles (16 in total): space buns, twin braids, idol pigtails, long waves, side part, messy, curly with a curl fringe.

### Accessories (+10, 34 in total)

Neko headband, halo, devil horns, flower sun hat, angel wings, devil wings, winged backpack, floating bubbles, nine fox tails, devil tail.

### Size

Morph targets are now position-only. The one GLB is 6.29 MB with 67,967 triangles, against a budget of 7 MB and 72k. The two old per-gender files were 9.5 MB together.

### Client

- `look.ts` lists every new mesh.
- The sun hat counts as a hat.
- Tall styles swap to a tidier style under hats and hoods.
- Varsity sleeves use the swatch accent.

### Backend (Codex)

- Append-only catalog entries.
- Outfit code **v6**: a 6-bit accessory index, 44 characters. Codes v2–v5 still decode.

### Review renders

`design/avatar-unisex/wardrobe-outfits.png` (the ten reference outfits), `wardrobe-hair.png` and `wardrobe-accessories.png`, made with `scripts/avatar_review/wardrobe_sheet.py`.

## Changed files (Claude Code)

- **New:**
  - `scripts/avatar/v2_wardrobe.py`
  - `scripts/avatar_review/wardrobe_sheet.py`
  - `docs/features/SHARED-AVATAR-WARDROBE-V3.md`
  - `docs/maintenance/2026-11-09-cleanup.md`
  - this handoff
- **Avatar pipeline:**
  - `scripts/avatar/v2_hair.py`: optimised primitives and 7 new styles.
  - `v2_unisex.py`: hair built from head space, the wardrobe wired in, `flare_weights`, position-only morphs, budget 7 MB / 72k.
  - `v2_icons.py`: new icons; back-view icons for back and tail items.
- **Validation:**
  - `v2_validation.py`: new meshes, NORMAL morph deltas optional, budget.
  - `v2_accessory_validation.py`: the new accessories and `DetailBrown`.
  - `scripts/check_character_asset.py`: icon set, 7 MB.
- **Review and tests:** `scripts/avatar_review/sheet.py` (varsity accent); `scripts/test_avatar_asset.py` (89 icons, budgets, a coverage test for the new meshes).
- **Client:** `apps/client/src/avatar/look.ts`.
- **Regenerated:** `apps/client/assets/avatar/*` and `apps/client/src/avatar/icons.generated.ts`.
- **Fix:** `apps/client/app/login.tsx`. The client expected schema `0016`, but the server reports `0017`; this caused the "local service unavailable" error.

## Actual tests and results

- `backend`: `pytest -q` gave **517 passed**. This includes Codex's v6 and catalog tests, re-run by Claude in the normal environment.
- `scripts/test_avatar_asset.py` and `scripts/test_avatar_review.py` gave **59 passed**: structure, morphs, layer enclosure, seated cloth, accessory attachment across morphs and poses, and the new coverage test.
- `scripts/check_character_asset.py` on the bundled asset: passed. Generation is deterministic; a second run produced a byte-identical file.
- `apps/client`:
  - `tsc`: passed.
  - `lint`: passed.
  - Node tests: **70 passed**.
- `ruff` on the changed scripts: no findings.
- **Not run:**
  - Device testing. The Playwright avatar-lobby e2e passed later; see the follow-up.
  - Three.js toon rendering. Visual checks used the software renderer only.

## Known limits / follow-ups

- Clothing shells come from the 2.2k garment LOD, so cut edges stay low-poly. Armhole and sleeve cuts are no longer stair-stepped: see the follow-up below.
- Plaid and striped patterns are not textures. Stripes are geometry bands; the casual-girl skirt is a plain pleated skirt.
- Large back items (fox tails, wings, bubbles) can clip the backpack or cape when worn together. There is one item per attachment point, so only the cape, backpack and wings conflict, and those share the `back` point already.
- Plaid is still not a texture: client tinting is by material, and a texture would change the material contract.
- The Avatar Studio hair list is now 16 cards; it may need a scroll or grid review on small phones.

## Follow-up (2026-11-09, leader approved all follow-ups)

- **Sun hat:** sits 4 cm lower so the brim rests on the hair, with a slightly drooping brim and a taller crown, so short spiky tips no longer poke through. Checked on 6 hair styles.
- **Smooth arm cuts:** a new `v2_unisex.arm_field()` gives a continuous signed field for the arm region. `sleeves`, `no_arms` and the wardrobe `arms_only` cut along the real boundary instead of a yes/no test, which left stair steps. Skinning still uses `arm_param`.
- **Regenerated assets:** 6,289,940 bytes, 67,968 triangles. The review sheets were re-rendered.
- **Avatar Studio hair and eye pickers on small phones:** Codex changed them to horizontal scrollers. Claude ran Playwright `e2e/avatar-lobby.mjs`: all 7 checks pass. See [the studio handoff](SHARED-AVATAR-WARDROBE-V3-STUDIO.md).
