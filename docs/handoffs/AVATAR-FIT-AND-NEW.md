# AVATAR-FIT-AND-NEW handoff

**Owner and agent** Codex  
**Branch** `feature/blender-pipeline` based on `f4c243d` (`origin/main`)  
**Date** 2026-11-21  
**Approval** [Leader's direct brief](../agent-prompts/CODEX-AVATAR-FIT-AND-NEW.md)  
**Status** Fit, assets and Avatar Studio verified. Outfit-slot support is blocked by the clothing index capacity.

## Implementation

The final Blender pass opens the waist and adds hem and elbow folds to the upper garments. It eases the trouser seat and knees, widens the cargo and wide cuts, and adds a small cuff break. The shirt and tie move together, and the blazer uses a smaller ease allowance than the casual jackets. The existing skirts already flare from their waistbands. Existing fit changes preserve topology, UVs and quantized skin weights, and apply the displacement to the three morph targets. The stage's GLB audit compares all hair and unrelated geometry payloads byte for byte against the BLENDER-01 and hair build supplied in this worktree.

- **NTHU puffer jacket** uses quilted lofts, the stand collar, an oversized zip and hand-drawn white 清華 strokes on the chest. Its featured color is Tsinghua purple.
- **Bubble-tea beanie** uses knitted stitches, pearl bobbles and a striped straw pom. It skins to the existing head joint. Its featured color is milk tea.
- **Chef apron set** uses a neck strap, bound canvas, a spoon and chopsticks in the front pocket, and a BITE patch. It uses the outer slot to layer over the T-shirt. Its featured color is paprika.

Each item has four tints and an Epic catalog entry. Unlock rules remain with the lead. The active Studio uses its registered fallback thumbnails until the icon registry is refreshed. The checked-in PNGs are 256 px item-only Blender renders in the featured colors. The `feature/avatar-icons` tip is outside this base. These renders use the existing icon script's front view, 22° field of view, bounds-based zoom, and vertical framing.

| Asset | Triangles before → after | Final bytes |
| --- | ---: | ---: |
| Boy | 454,556 → 492,528 | 19,337,412 |
| Girl | 448,714 → 486,686 | 19,110,080 |

Blender creates and triangulates the new cloth meshes and uses BMesh spheres for raised details. The existing writer packages the original skin, clips and accessors plus three new skinned mesh nodes. [Blender Mesh API](https://docs.blender.org/api/current/bpy.types.Mesh.html?highlight=_sel), [BMesh operators](https://docs.blender.org/api/current/bmesh.ops.html?highlight=create_uvsphere), [glTF mesh and skin requirements](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html).

## Review artifacts

- [Comparison sheet](../../.cache/blender-fit/compare.png) contains six before/after outfits on Boy and Girl in Idle and Wave, followed by both bodies wearing each new item in both poses.
- [Avatar Studio screenshots](../../.cache/blender-fit/in-app.png) show the puffer, beanie and apron in exported Expo Web. The full-size captures are [Puffer](../../.cache/blender-fit/in-app-puffer.png), [Beanie](../../.cache/blender-fit/in-app-beanie.png), and [Apron](../../.cache/blender-fit/in-app-apron.png).
- [Three.js detail views](../../.cache/blender-fit/three-preview.png) show the puffer and beanie together in Wave.

## Changed files and contracts

- `scripts/avatar/blender/{fit_settings,garment_fit,wardrobe_items,finish_fit,compare_fit}.py` define, bake and verify the final stage. `render_fit.py` and `contact_fit.py` generate the review and item icons.
- `scripts/avatar/finish.py` runs the fit stage after the existing steps and publishes the finished sizes, hashes, mesh names and material names.
- `apps/client/assets/avatar/` has the two regenerated GLBs, the manifest and three dedicated icon PNGs.
- `backend/app/modules/club/avatar_catalog.py` appends the three entries. `backend/tests/test_avatar_v3.py` covers catalog order, fit, icons and outfit round trips. Catalog additions use the existing response shape and appearance storage. The stage uses local project art and does not require account data, media, credentials or new dependencies.

## Fit rebuild

Run from this worktree using Blender 5.3.0 and the project virtualenv. The normal build can produce source or hair-baked GLBs. Then run the finishing driver for the full wardrobe.

```sh
.venv/bin/python scripts/avatar/build.py --source --out .cache/blender-fit/rebuild
.venv/bin/python scripts/avatar/finish.py --assets .cache/blender-fit/rebuild
/snap/bin/blender -b --factory-startup --python-exit-code 1 \
  -P scripts/avatar/blender/render_fit.py -- \
  .cache/blender-fit/before apps/client/assets/avatar .cache/blender-fit/views
.venv/bin/python scripts/avatar/blender/contact_fit.py .cache/blender-fit/views \
  --icons apps/client/assets/avatar/icons
```

`.cache/blender-fit/before` contains the two incoming GLBs from this worktree. Use `scripts/avatar/blender/compare_fit.py BEFORE AFTER` to compare against those assets. It runs the existing `compare_glb.py` checks with an explicit fit allowlist for positions, normals and morph deltas, validates the three appended material and node layouts, and checks skin and budgets against the full output. Deliberately changed Body, Hair and T-shirt skin-weight accessors were all rejected. Two independent fit passes from the supplied baseline produced identical GLBs and manifest. The driver also accepted the shipped files as already finished.

## Actual checks and remaining work

- Playwright loaded both GLBs with HTTP 200 and rendered all three items in Avatar Studio. It changed puffer tint and pose, switched body, and saved the Girl in the apron and beanie through FastAPI with a disposable SQLite database. The preview and test processes exited. [Studio log](../../.cache/blender-fit/studio.log).
- The client suite has 143 passing tests and one inherited failure. `the current body lists matching and shared styles only` still expects the old Girl hairstyle list. Client typecheck and Expo web export passed. Client lint reported no errors and 27 existing warnings. [Client test log](../../.cache/blender-fit/client-tests.log).
- The avatar, outfit-code and Blender test selection has 289 passing tests and four failures, all from the apron outfit-code limit. The earlier full backend run also caught an old assertion which assumed Swordsman boots would always be last. The final selection confirms that the compatibility test passes with the original slot pinned. [Final Python test log](../../.cache/blender-fit/final-python-tests.log).
- Ruff, the source-rig pose check and `git diff --check` passed. The scope gate flagged only the three pre-existing untracked briefs. [Scope log](../../.cache/blender-fit/scope.log).
- The five-bit clothing field in outfit codes has 31 equipped values after reserving zero. The worktree started with 30 clothing entries. Appending both outers exposes a server-side encoding error when saving the apron to an outfit slot. Its avatar appearance saves normally. Fixing the shared codec requires approval to add `backend/app/modules/club/outfits.py` to the allowed scope.
- Native hardware, extreme body sliders and all possible item combinations were outside the visual review.

## PR draft

**Relax avatar garments and add three campus wardrobe items**

Gives existing tops, jackets and trousers more ease and adds a Tsinghua puffer, a bubble-tea beanie and a chef apron for both avatars. Includes a validated Blender build, item-only icons, and paired Idle and Wave renders. Review the outfit-code capacity change and finish icon registration before release.
