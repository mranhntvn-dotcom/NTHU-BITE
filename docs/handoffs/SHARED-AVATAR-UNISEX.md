# SHARED-AVATAR-UNISEX Handoff — one shared chibi body on the team base mesh

**Owner:** Shared avatar (Social / Together readers)
**AI agent used (if any):** Claude Code
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct user assignment, no GitHub Issue or PR created
**Date:** 2026-11-09
**Status:** Implemented and integrated (bundled asset, catalog, outfit codes, client). Human UI acceptance in the running app is pending.

**Owner scope / base commit:** `46b1f797614ab04d966f4d207de28013ec5ea970`. The workspace was already dirty; no stash, reset, checkout, commit or push was done.
**Shared changes and approval:** On 2026-11-09 the user, acting as leader, approved two things:
- **Model:** replace the two bodies with one shared body built on their own base mesh, `chibi character 3d model.glb` (moved on 2026-11-09 to the ignored `.local/inputs/reference-models/`).
- **Integration ("tôi duyệt, hãy apply đi"):** one GLB, `body_type` kept as a **look preset**, catalog eyes, hair `bobtails`, accessory `hair_clip`, outfit code v5, and the larger triangle budget.

The earlier `sample model.glb` is a Sketchfab fan model of the commercial game Mini World (CC-BY 4.0). It was **not used**.

## Summary (human-readable)

- Everyone now renders on one GLB, `apps/client/assets/avatar/bite-avatar-v2.glb`. The two per-gender files are gone.
- **Base body:** the team's bald chibi mesh, a Tripo export of ≈344k triangles. `scripts/avatar/import_base_body.py` decimates it to 5.2k triangles (body) and 2.2k triangles (garment source) and saves `scripts/avatar/data/base_body.json` (197 KB). The skin is the tintable `Skin` material.
- **Rig:** the same 27 joint names, measured on the body. Head centre is 0.985 m, hips 0.36 m and neck 0.69 m. Arms rest in an A-pose. Skin weights are smooth two-bone weights along the spine, arms (by distance to the arm chain) and legs (thigh, then calf, then foot).
- **Clips:** Wave and Cheer are re-tuned. Sit keeps the 0.40 m hips and turns each arm toward the lap.
- **Clothes:** shells offset from the body and clipped by planes. Skirt, dress and gown add flared lathes that follow the hips above the hip joint and each thigh below it, so the lap stays covered when seated.
- **Face:** decals are projected onto the head and enlarged 1.2×.
  - `Face_<expr>`: round eyes.
  - `FaceLash_<expr>`: eyes with lashes.
  - `Iris_<expr>`: grey underlay with no outline, tinted with the eye colour.
- **Hair and accessories:** all v2 items are moved per bone onto the new body, with fit nudges for glasses, backpack, belt bag, cape, wings, tails and neck pieces. New items: `Hair_bobtails` and `Acc_hairclip`.
- **Backend:**
  - `eyes {style, color}` in Appearance and Outfit (styles `round`/`lash`; colours `brown`/`blue`/`green`/`gray`).
  - When `eyes` is missing (older clients or older rows), it is derived from `body_type`: male → round, female → lash, colour brown. Existing looks keep their eyes.
  - Body types are labelled "Boy look" / "Girl look" with `default_hair` short/bobtails and `default_eyes` round/lash.
  - Hair `bobtails` (9th style) and accessory `hair_clip` (24th, head point) are appended.
  - Outfit code **v5**: 4-bit hair style plus eye style (1 bit) and eye colour (2 bits), still 39 characters. Codes v2, v3 and v4 still decode.
- **Client:**
  - `normalizeAppearance` fills preset eyes when they are missing.
  - `resolveLook` shows `<prefix><face>` plus `Iris_<face>` and tints the iris.
  - `AvatarFigure` loads one GLB.
  - Camera framings move to the new head and hips.
  - Studio: the "Face, hair & eyes" tab has eye style cards and eye colour swatches. The body tab explains the presets.
- **Review renders:** `design/avatar-unisex/` (turnaround, faces, poses, accessories).

## Changed files

- **New:** `scripts/avatar/import_base_body.py`, `scripts/avatar/data/base_body.json`, `scripts/avatar/v2_unisex.py`.
- **Generator:**
  - `scripts/avatar/v2_generate.py`: emits the single body, a manifest with `bodies.neutral` and `body_presets`, and icons.
  - `scripts/avatar/v2_icons.py`: `eyes_*`, `hair_bobtails` and `hair_clip` icons; `body_male`/`body_female` show the presets.
  - `scripts/avatar/v2_writer.py`: eye-style and iris texture layers, plus face-texture and extra-colour hooks.
  - `scripts/avatar/v2_character.py`: per-body `BODY` table, kept for the hair and accessory sources. Male and female values are byte-identical to before.
- **Validation:**
  - `scripts/avatar/v2_validation.py` and `v2_accessory_validation.py` are retargeted to the shared body:
    - head, hip and neck constants
    - new meshes and materials; iris needs no outline
    - 13 textures
    - 44k triangle budget
    - chest/hip and thigh sample bands, with side rays near the arms skipped
    - thigh-following flare counted as a lower layer
    - hair clip distance limit
  - `scripts/check_character_asset.py`: new icon set; default asset path.
- **Review tooling:** `scripts/avatar_review/sheet.py` (one GLB, eyes, preset looks).
- **Tests:** `scripts/test_avatar_asset.py` (v2 section rewritten for the shared body), `scripts/test_avatar_review.py` (presets, eye test, tails checked from behind).
- **Assets:**
  - `apps/client/assets/avatar/bite-avatar-v2.glb`, `bite-avatar-v2.json` and `icons/` (57 icons) are regenerated.
  - `bite-avatar-v2-male.glb` and `-female.glb` are removed. They were untracked generated files, reproducible from the pipeline.
  - `apps/client/src/avatar/icons.generated.ts` is regenerated.
- **Backend:** `backend/app/modules/club/avatar_catalog.py`, `outfits.py`. Tests: `backend/tests/test_avatar_v2.py`, `test_avatar_v1.py`, `test_avatar_accessories.py`.
- **Client:** `apps/client/src/api/character.ts`, `src/avatar/look.ts`, `AvatarFigure.tsx`, `AvatarCanvas.tsx`, `AvatarStudio.tsx`, `tests/avatar-normalize.test.mjs`, `e2e/avatar-lobby.mjs` (tab label).
- **Docs:** `docs/API.md`, `docs/features/SHARED-AVATAR-V2.md`, this handoff. Design renders: `design/avatar-unisex/*.png`.

## API / schema / shared-contract impact (approved)

- **No DB migration.**
- **Appearance and Outfit gain `eyes`.** It is optional on input and always present on output, so older rows and clients keep working.
- **Catalog additions:**
  - `eyes`
  - `body_types[].default_eyes`
  - `default_hair` for female changes from `bob` to `bobtails`
  - new body-type labels
  - hair style 9, accessory 24
- **Outfit code:** new codes are v5. Old codes still decode.
- **Assets:**
  - One file instead of two: ≈5.6 MB versus ≈9.5 MB before.
  - 40,989 triangles in the file, budget 44k. Only one face, eye and hair variant per slot is visible at a time.
- **Proportions changed.** The head is ≈42% of the height instead of ≈52%, and the hips sit higher. Lobby chairs keep the 0.40 m seat.

## Actual tests and results

- `backend`: `.venv/bin/python -m pytest -q` gave **474 passed**. That count includes new tests for:
  - eyes defaults and validation
  - v5 round-trips with every eye combination plus `bobtails` and `hair_clip`
  - v4 decoding with preset eyes
  - refusing `bobtails` in v4
- `.venv/bin/python -m pytest scripts/test_avatar_asset.py scripts/test_avatar_review.py -q` gave **57 passed**. That covers generation determinism, manifest and icons, corruption rejection, morph visibility, layer enclosure (6,480 torso, 3,888 lower and 59,292 seated samples), accessory attachment across morphs and poses, shared-body proportions, and render-level checks.
- `scripts/check_character_asset.py` on the bundled GLB: passed.
- `apps/client`:
  - `npx tsc --noEmit`: passed.
  - `npm run lint`: passed.
  - `node --test --test-isolation=none tests/*.test.mjs`: **70 passed**.
- `ruff`: no new findings in the lines this task touched. Pre-existing E501/E731 findings remain in older catalog, costume and test lines.
- **Not run:**
  - The Expo app in a browser or device, and the Playwright e2e scripts (including `e2e/avatar-lobby.mjs`).
  - Visual acceptance in three.js with the toon shader.
  - Old saved outfit codes from real user data. Only fixtures and generated codes were checked.

## Known problems / incomplete criteria

- In the Sit pose, the inside of the dress and gown flare shows dark from some angles. The lap coverage check passes.
- Shoulder fabric stretches a little when the arms are raised (Wave, Cheer).
- From the front three-quarter view the fuller body hides the slim cat tail. It is visible from the side and back.
- Lobby and Profile framings were only adjusted numerically. Check them in the app.
- The base body is a Tripo AI export supplied by the team. Check the Tripo plan's output licence (attribution on free plans) before public release. Do not commit the 10.9 MB source GLB at the repository root; the derived JSON is enough.
- `body_type` still appears in API and outfit codes for compatibility. It no longer changes the body shape.

## Integration notes and next agent instructions

- **Regenerate bundled assets:** `python3 scripts/avatar/generate_avatar.py --out apps/client/assets/avatar --force --icons-module apps/client/src/avatar/icons.generated.ts`.
- **Review renders:** `python3 scripts/avatar/v2_unisex.py --out .cache/avatar-unisex --sheet design/avatar-unisex`.
- **Re-import the base body** (only if the mesh changes; needs numpy and fast-simplification in a scratch venv): `scripts/avatar/import_base_body.py "<file>.glb"`.
- **Adding items:** append only.
  - Hair: `avatar_catalog.HAIR_STYLES`, `v2_icons.HAIR_STYLES`, `look.ts MESHES` and `v2_validation.VISIBLE`.
  - Accessories: also `v2_accessory_validation.ACCESSORIES`, `v2_icons.ITEM_MESHES` and `check_character_asset` icons.
  - Hair codes support up to 16 styles in v5.

## Security/privacy notes

No new user data beyond the cosmetic eye choice, which is validated against the catalog. No paid or cloud dependency. The optional import tooling runs locally. The old fan model was inspected for metadata only and not used or redistributed.
