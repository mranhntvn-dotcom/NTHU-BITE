# SHARED-AVATAR-V3 handoff: avatar rebuild on the boy/girl base meshes (in progress)

**Owner:** Shared avatar (leader-approved High-impact refresh, 2026-11-10; direct assignment, no Issue number)
**AI agents:** Claude Code (rig, skinning, garments, hair, GLB writer, poses) and Codex (textures; later catalog/client wiring)
**Branch:** `feature/accounts-together-reform` (nothing committed; none of the avatar files are tracked by git)
**Date:** 2026-11-10 · **Status:** work in progress (hair and clothes built 2026-11-10; face, accessories and app wiring pending)

## Decisions so far

- The owner asked for the old 3D assets to be deleted and rebuilt. Deleted on 2026-11-10: the whole v2
  generator (`scripts/avatar/` as it was), `apps/client/assets/avatar/` (GLB, manifest, icons),
  `design/avatar-chibi`, `design/avatar-unisex`, the NTHU-VJ-01 jacket viewer (`design/merch/`), earlier v3
  experiments and their caches. Kept: the client display code (`apps/client/src/avatar/**`, including the
  new Avatar Studio UI by Codex) and `design/avatar-v3/preview.html`.
- New base: two team-supplied Tripo meshes, `Refs/boy_model_3d.glb` and `Refs/girl_model_3d.glb`
  (about 5k vertices each, unrigged). One body per file; same joint, mesh, material and clip names.
- Design direction: the team's concept boards `Refs/New1.png` and `Refs/New2.png`; other images in
  `Refs/` are inspiration for clothes and hair. Original designs only: no other game's characters,
  assets or names in code, assets, UI or docs.
- Asset budget raised by the owner to 10 MB per GLB.

## What exists now (`scripts/avatar/`, Python 3 + Pillow only)

| File | Author | State |
|---|---|---|
| `import_base.py` | Claude | Done. Imports both GLBs to `data/base_boy.json`, `data/base_girl.json` (1.25 m, feet on y = 0). |
| `geom.py` | Claude | Done. Vectors, normals, grid/tube/ellipsoid, triangle clipping, quaternions. |
| `rig.py` | Claude | Done. `Body(name)` measures landmarks on each mesh (crotch, armpit, neck, chin, knee, ankle, arm chain), places the shared 20 joints, computes skin weights, garment shells (`shell`), `front_z`, and a head radial table (ears excluded) for hair and face. |
| `poses.py` | Claude | Done. Idle, Wave, Cheer, Sit as target directions solved per body, so both bodies reach the same pose. |
| `writer.py` | Claude | Done. GLB writer: skin, 3 morph targets (`width`, `head`, `proportions`), textures, clips, attachment nodes. No outline meshes (soft style). |
| `hair.py` | Claude | Done (first pass). Lock-based hair: scalp cap + spline locks with a lens cross-section and rounded/pointed tips, head/ear/torso collision, height-based UVs with its own `shine_texture` (broken highlight ring, strand streaks, darker undersides). Styles: `short`, `messy`, `part` (boy-leaning), `bob`, `long`, `twintails` (+ `HairTie`), `bun` (girl-leaning); every style is built on both bodies. |
| `faces.py` | Claude | Done (first pass). Ten original faces drawn with Pillow into two atlases (`FaceInk`: pupils, lids, lashes, shine, brows, mouth, blush; `Iris`: greyscale eye shapes tinted by the Iris colour). Boy set `bright, grin, cool, wink, sleepy`; girl set `sweet, joy, sparkle, cheeky, shy`; every face is a `Face_<name>` mesh on both bodies, mapped on the head front (`Body.front_z`). |
| `garments.py` | Claude | Done (first pass). `Fit` hull tables (trunk radius per height/angle, arms excluded), fields, loose-fit pushes, `hem_tube` (ring-built lower body of tops), skirt envelope so tops always hang over skirts, ring-built skirts, strips, patches, buttons, soles. |
| `wardrobe.py` | Claude | Done (first pass). 21 garments + split underwear, materials, extra textures (stripe, pinstripe, stars). |
| `build.py` | Claude | Done. `.venv/bin/python scripts/avatar/build.py --out .cache/avatar-v3` writes `bite-avatar-boy.glb`, `bite-avatar-girl.glb`, `bite-avatar-v3.json`. |
| `textures.py`, `test_textures.py` | Codex | Delivered: `face_image`, `hair_texture`, `print_image`, `tie_texture`. 46 tests pass (run by Claude). Contact sheet: `.cache/avatar-v3-textures/contact-sheet.png`. Codex finished; its handoff is `SHARED-AVATAR-V3-TEXTURES.md`. Not yet wired into `wardrobe.py`. |

Measured landmarks (metres): boy crotch 0.525, armpit 0.747, neck 0.900, knee 0.295, ankle 0.065;
girl crotch 0.575, armpit 0.732, neck 0.870, knee 0.342, ankle 0.110.

## Verified

- Both GLBs build: boy 8.07 MB / 141.8k triangles, girl 7.87 MB / 138.1k triangles, 31 meshes each
  (`MAX_TRIANGLES` raised to 200k: only Body + one item per slot is drawn, about 30k triangles per outfit).
- Meshes: `Body`, `Under_top`, `Under_shorts` (visible by default; the app should hide `Under_top` under any
  Top/Dress), `Hair_{short,messy,part,bob,long,twintails,bun}`, `Top_{tee,shirt,hoodie,stripe,cardigan}`,
  `Neck_tie`, `Outer_{blazer,varsity}`, `Bottom_{pleated,ruffle,wide,straight,cargo,shorts}`, `Dress_starry`,
  `Legs_{tights,warmers}`, `Shoes_{sneakers,hightops,boots,loafers}`.
- Outfits after the Refs boards (school shirt + tie + pleated skirt; starry tiered dress + boots; blazer +
  tie + cuffed trousers; pinstripe bell-sleeve cardigan + wide jeans; stripe knit + ruffle skirt + tights +
  leg warmers + loafers; NTHU hoodie + wide pants; varsity + cargo) rendered on both bodies in four views
  with `design/avatar-v3/preview.html` (Playwright, soft ramp). Review sheets: `.cache/avatar-v3/review/`
  (`lookbook.png`, `hair-sheet.png`, and `render.mjs`, the headless render helper used).
- Boy trousers (`Bottom_wide`, `Bottom_straight`, `Bottom_cargo`) use a straight-falling cut
  (`garments.leg_straight`: constant radius around each leg, no flare) and a high-rise ring-built seat
  (`garments.trouser_seat`: hugs the body only at the waistband, eases out over the lower belly to the
  leg outline, hem tucked inside the legs) at the owner's request. `skirt_envelope` includes that seat
  outline on the boy (`TROUSER_R`), so tops always clear it. The girl keeps the flared cut.
- Wave, Cheer and Sit spot-checked with clothes; `check_poses.py` passes; `test_textures.py` 46 passed.
- Not verified: anything in the app. No device or in-app check has been done.

## Integration (started 2026-11-10, owner-approved split)

Contract: `docs/features/SHARED-AVATAR-V3.md` (catalog v3, appearance v3, mesh/material table, tint
rules, defaults, migration).

- Claude (done): GLBs exported to `apps/client/assets/avatar/` (`build.py` now defaults there);
  `apps/client/src/api/character.ts` v3 types, `DEFAULT_OUTFIT`, `normalizeAppearance`;
  `apps/client/src/avatar/resolveLook.ts` (pure resolver, re-exported by `look.ts`); `AvatarFigure.tsx`
  loads one GLB per body type and toggles meshes by glTF mesh name; `AvatarCanvas` face framing for
  the taller heads; tests `tests/avatar-normalize.test.mjs`, `tests/avatar-look.test.mjs` (8 pass);
  `scripts/avatar/render_preview.mjs` (headless render helper).
- Codex 1 (done, handoff `SHARED-AVATAR-V3-BACKEND.md`): catalog v3, validation, migration on read,
  outfit code v7, backend tests, `docs/API.md`. Its contract clarifications are recorded in the contract.
- Codex 2 (done, handoff `SHARED-AVATAR-V3-STUDIO.md`): Studio on v3 (body type switch, face/hair by
  set, new slots, tie/dress rules), `scripts/avatar/render_icons.mjs`, v2 script cleanup, the three stale
  backend tests. Its sandbox could not start Chromium, so Claude ran `node scripts/avatar/render_icons.mjs`
  (39 icons, 680 KB, `icons.generated.ts` regenerated).

### Verified by Claude (2026-11-10)
- Backend `cd backend && ../.venv/bin/python -m pytest`: **472 passed**.
- Client: `npx tsc --noEmit -p .` 0 errors; `npm run lint` 0 errors (25 warnings, none new in the avatar
  files' error count); `npm test` **99 passed**.
- Rendered web app (Expo export, disposable FastAPI/SQLite, Playwright 390×844): Profile shows the
  default boy; Studio switches Boy → Girl (girl default look), Face & hair lists the girl set first,
  Top tab shows icons and swapping shirt → striped knit drops the tie; Save avatar succeeds; no page or
  console errors. Screenshots were kept only in the session scratchpad.
- Not verified: native device (iOS/Android), lobby/table scene with several avatars, load time of the
  two GLBs on a phone.

### Polish left
- Body type cards show "B"/"G" letters (no `body_*` icons); face icons are too far out to tell faces
  apart; garment icons include the body. `e2e/avatar-lobby.mjs` still expects v2.
- Owner to confirm the repeated-colour palette in the contract before outfit codes are shared.

## Known issues / next steps (in order)

1. ~~Poses~~ **done 2026-11-10**: Sit hips height is now derived from each body's knee height and thigh
   length; Cheer is a wide V (hands at least 14 cm from the head); standing poses keep each mesh's own
   leg stance (straightening the boy's thigh had sunk his feet 7 mm). Check:
   `.venv/bin/python scripts/avatar/check_poses.py` (CPU skinning of every key frame; passes).
2. ~~Face~~ **first pass done 2026-11-10** (`faces.py`, own atlases; Codex's `face_image` is no longer used).
   The app must show exactly one `Face_*` mesh and tint the `Iris` material for eye colour.
3. ~~Hair~~ **first pass done 2026-11-10** (`hair.py`). Retune bang length once the face decal exists
   (bangs end about 0.0-0.1 head radii above the head centre today).
4. ~~Clothes~~ **first pass done 2026-11-10**. Accessories still to do: headband, ribbon headband,
   cat ears, cap, glasses, headphones, choker, bag. Known limits: skirts are partly weighted to the
   thighs, so Sit looks rough at the lap; the blazer is boxy so it clears skirts; long hair can be
   crossed by a raised arm (Wave).
5. Second Codex task once the mesh list is final: backend wardrobe catalog (replace v2 items, migrate
   saved avatars to defaults), client wiring to the two GLBs (`look.ts` mesh list, `AvatarFigure`
   asset per body type), item icons and `icons.generated.ts`, tests and docs (`docs/API.md`).
6. Cleanup still pending: `scripts/avatar_review/`, `scripts/check_character_asset.py`,
   `scripts/test_avatar_asset.py`, `scripts/test_avatar_review.py` reference the deleted v2 pipeline.

## Risks

- **The app does not bundle right now**: `AvatarFigure.tsx` and `icons.generated.ts` still `require` the
  deleted `bite-avatar-v2.glb` and icon PNGs. Typecheck passes; Metro (web/native) will fail until step 5.
- The backend catalog still lists v2 items and mesh names.
- Asset size: about 9 MB of the 10 MB budget is used (boy 8.96 MB, girl 8.54 MB with faces). Accessories may need vertex quantization
  (KHR_mesh_quantization) or fewer hair rows to fit.
- Nothing here is committed; the generator and data files exist only in this working tree.
- `Refs/` contains third-party reference images (one has a creator watermark): do not commit that folder.

## Related

- Avatar Studio UI redesign by Codex: `docs/handoffs/SHARED-AVATAR-STUDIO-UX.md` (typecheck, lint on its
  files and 86/86 client tests passed when Claude ran them; no rendered-UI check yet).
- Prompts: `docs/agent-prompts/CODEX-AVATAR-STUDIO-UX.md`, `docs/agent-prompts/CODEX-AVATAR-V3-TEXTURES.md`.
