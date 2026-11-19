# CODEX-AVATAR-OUTFIT-REDO — Special outfits and shared wardrobe

**Owner** Shared Avatar  
**Agent** Codex  
**Branch** `agent/codex-outfit-redo`  
**Date** 2026-11-19  
**Status** Ready for visual review  
**Scope** [Direct outfit brief](../agent-prompts/CODEX-AVATAR-OUTFIT-REDO.md). Baseline `bf958c3` with the two briefs added by `03edd07`. Worktree changes are uncommitted.

## Special outfits

| Preset | Garment and accessory changes | Front, ¾, back |
| --- | --- | --- |
| Blindfold Sorcerer | Mid-thigh navy coat with a raised collar, hidden zip, welt pockets, side seams and self-fabric cuffs. Black blindfold with a rear knot. The side band is 30 mm tall and the front widens over the eye shapes. | [Turnaround](../../.cache/outfit-redo/p-sorcerer.png) |
| Curse King | Ankle-length ivory wrap robe with left-over-right lapels and thin dark piping. Moderated sleeve flare, narrow tied obi and a small hem split. Keeps dark loafers. | [Turnaround](../../.cache/outfit-redo/p-curse.png) |
| Rookie Sorcerer | Waist-length navy uniform with gold buttons, a turned hem and a red hood folded onto the back. Navy trousers and red lace-up sneakers with white soles. | [Turnaround](../../.cache/outfit-redo/p-vessel.png) |
| Black Swordsman | Fitted-waist black coat with a stand collar, knee-length flared hem, silver piping and a buckled belt. The back accessory has a diagonal chest strap and clasp. The lower piping follows the coat's mesh rings through Sit. | [Turnaround](../../.cache/outfit-redo/p-sword.png) |

## Shared pieces

| Garment meshes | Changes |
| --- | --- |
| `Top_tee`, `Top_shirt` | Neck binding or turn-down collar, turned hems and sleeve edges. The shirt has a buttoned placket and welted patch pocket. |
| `Top_hoodie` | Draped hood with a rolled opening, agleted cords, rib bands and a shaped kangaroo pocket. |
| `Outer_blazer`, `Outer_varsity` | Blazer lapels and pocket flaps with folded edges. Varsity jacket with contrast sleeves, ribbed collar, cuffs, striped hem, snap front and welt pockets. |
| `Bottom_wide`, `Bottom_straight`, `Bottom_cargo` | Waist shaping and rounded hems. Straight trousers use a slim main-fabric turn-up and a separate accent pocket welt. Cargo trousers have raised side pockets and flaps. |
| `Shoes_sneakers`, `Shoes_hightops`, `Shoes_boots`, `Shoes_loafers` | Upper and sole share one continuous profile with coincident boundary positions and skin weights. Laces, shaft rings and a loafer vamp use the existing materials. The shared boot build also supplies the Lightning Knight soles. |

[Wardrobe sampler](../../.cache/outfit-redo/wardrobe-sampler.png) · [Phone-scale comparison](../../.cache/outfit-redo/phone-scale.png) · [Lightning Knight review](../../.cache/outfit-redo/knight.png)

The preview folder also contains Wave, Cheer and Sit sheets for the boy presets and the shared wardrobe looks on both rigs. The software renderer used the exported GLB geometry, resolved catalog colors, default body morphs and the rig pose transforms.

## Changed files and contracts

- `scripts/avatar/garments.py`, `wardrobe.py` and `special.py` generate the wardrobe geometry.
- `apps/client/assets/avatar/bite-avatar-boy.glb`, `bite-avatar-girl.glb` and `bite-avatar-v3.json` are regenerated exports.
- `backend/app/modules/club/avatar_catalog.py` supplies the preset and colorway tints. The Rookie preset uses the existing custom accent field for its white sole. Previously saved Rookie looks pick up the geometry and can get the white sole by reapplying the preset.
- `backend/tests/test_avatar_v3.py` covers the longer Rookie code caused by the added RGB accent. `apps/client/tests/avatar-studio-catalog.test.mjs` checks the resolved preset colors.

Mesh and material names, catalog IDs and order, outfit-code versions and API schemas are preserved. The change has no migration, dependency, security or privacy impact. The asset comparison confirmed byte-identical hair and face payloads, plus the Lightning Knight robe, socks and rapier mesh data.

## Asset budgets

| Bundle | Bytes | Triangles | Change from baseline |
| --- | ---: | ---: | ---: |
| Boy | 9,798,280 | 235,448 | −207 triangles |
| Girl | 9,543,724 | 228,481 | +2,886 triangles |

Both bundles meet the 10,000,000-byte and 260,000-triangle limits and the +8,000-triangle clothing allowance. Rebuild both GLBs from source after combining with the parallel hair changes and check the combined byte budget. [Manifest and geometry comparison](../../.cache/outfit-redo/assets.log)

## Actual checks

| Check | Result |
| --- | --- |
| `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar` | Passed. Verified GLB hashes, counts and exported name order. [Build output](../../.cache/outfit-redo/build.log) |
| `.venv/bin/python scripts/avatar/check_poses.py` | Passed floor contact and hand-to-head clearance on every keyframe. [Pose output](../../.cache/outfit-redo/poses.log) |
| Shoe seam regression | Reproduced the overlapping upper on the baseline. Passed for all four shared shoe styles on both bodies after the fix. [Output](../../.cache/outfit-redo/shoes.log) |
| Backend `pytest -q` | 752 passed and one Starlette deprecation warning with a worktree-local test runner that uses an FD write for asyncio's internal wakeup. The standard command stalled in the sandbox because the wakeup's socket send was denied. [Full output](../../.cache/outfit-redo/backend.log) |
| Backend avatar catalog suite | 46 passed with the same runner. Ruff passed on the changed backend files. [Catalog output](../../.cache/outfit-redo/catalog-backend.log) |
| Client `npm run typecheck` and ESLint | Typecheck passed. ESLint exited zero with 27 warnings. [Typecheck](../../.cache/outfit-redo/typecheck.log) · [ESLint](../../.cache/outfit-redo/client-lint.log) |
| Client `NODE_OPTIONS=--test-isolation=none npm test` | 141 passed. The existing localhost HTTP test failed with `listen EPERM`. All 41 avatar tests passed on the final assets. [Full output](../../.cache/outfit-redo/client.log) · [Avatar output](../../.cache/outfit-redo/client-avatar.log) |
| Scope and diff | The social scope gate reports the shared files and two pre-existing brief paths against `origin/main`. The worktree changes match the direct assignment's file list. `git diff --check` passed. [Scope output](../../.cache/outfit-redo/scope.log) |

`render_preview.mjs` could not bind localhost, and direct Chromium launch hit the sandbox's shutdown restriction. Visual review used the software rasterizer at full and phone sizes. Browser Studio, a native device, the localhost client test outside the sandbox, and exhaustive garment intersections across slider values and interpolated frames were not verified.

## Round 2

| Review item | Change | Final turnaround |
| --- | --- | --- |
| Blindfold Sorcerer | The preset and accessory swatch both resolve to `#1B1B22`. The black band sits close to the head, measures 30 mm at the sides and widens across the eyes. A small knot and two short tails sit at the nape. | [Front, ¾, back](../../.cache/review2/p-sorcerer.png) |
| Black Swordsman | A continuous charcoal harness runs from the wearer's right shoulder to the left hip over the front and back of the coat. A small open metal buckle sits on the chest. The strap has its own material assignment so the coat color cannot hide it in the legacy preview. | [Front, ¾, back](../../.cache/review2/p-sword.png) |
| Curse King | Wrist-length kimono sleeves reduce the original flare and give the underside a squarer hanging fold. Warm ivory binding frames the crossed collar and hem. A raised charcoal knot and two short tails sit at the front of the obi. | [Front, ¾, back](../../.cache/review2/p-curse.png) |
| Rookie Sorcerer | The red hood has a rounded pouch, a rolled lip along the back and sides of the collar, and a dark red recessed lining. | [Front, ¾, back](../../.cache/review2/p-vessel.png) · [Hood profile](../../.cache/review2/rookie-hood.png) |
| Cargo trousers | Each standard cargo swatch gives the pockets a slightly darker shade of the main fabric. The flaps have shaped edges and an inward turn at the trouser leg. | [Hoodie and cargo](../../.cache/review2/base.png) |

[Varsity and shirt](../../.cache/review2/base2.png) · [Phone-scale review](../../.cache/review2/phone-scale.png)

| Final bundle | Bytes | Triangles | Change from original baseline |
| --- | ---: | ---: | ---: |
| Boy | 9,843,636 | 236,316 | +661 triangles |
| Girl | 9,589,044 | 229,360 | +3,765 triangles |

The build and `check_poses.py` passed. The GLB comparison verified that only the five reviewed meshes changed on either rig relative to Round 1. Shoes, straight trouser hems, varsity, shared hoodie and hair are covered by that comparison. The shoe seam check passed on both rigs. [Asset comparison](../../.cache/review2/assets.log) · [Pose output](../../.cache/review2/poses.log) · [Shoe check](../../.cache/review2/shoes.log)

Typecheck and all 42 client avatar tests passed. The full client run passed 142 tests and failed the localhost HTTP test at socket bind. The full backend run passed 752 tests with the test-process asyncio workaround. The focused backend rerun after the final catalog edits passed 113 tests. [Client avatar output](../../.cache/review2/client-avatar.log) · [Full client output](../../.cache/review2/client.log) · [Backend output](../../.cache/review2/backend.log) · [Final catalog checks](../../.cache/review2/catalog-backend.log)

The stock Chromium preview uses one override per material name. Studio applies colors per mesh, including accessory colors. Round 2 sheets use the exported GLBs and the Studio-resolved colors in the software rasterizer. The worktree-local Chromium preview reads those same per-mesh colors and requires a local listener. The sandbox rejected that listener. [Chromium helper](../../.cache/review2/render_chromium.mjs) · [Preview input](../../.cache/review2/looks.json) · [Browser output](../../.cache/review2/browser-preview.log)

Both bundles remain within the original budgets. Rebuild with the parallel hair work before checking the combined byte budget. Native and Chromium rendering, extreme body sliders and exhaustive garment intersections remain unverified for Round 2.

## PR description draft

**Title** Refine four boy Special outfits and shared avatar clothing

Rebuild the boy Special garments and shared wardrobe with fitted layers, folded edges and readable construction details. Replace overlapping shoe shells with a joined sole seam and apply the preset tints through the existing catalog. Review the front, ¾ and back sheets and sample animated poses. See the verification table for the sandbox-limited checks.
