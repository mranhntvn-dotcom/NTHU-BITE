# CODEX-AVATAR-SPECIAL-POLISH — Four Special avatar models

**Owner** Shared Avatar  
**Agent** Codex  
**Branch** `feature/ui-avatar-special`  
**Date** 2026-11-19  
**Status** Ready for visual review.

The user requested improvements to Gojo, Yuji, Sukuna and Kirito after the [Lightning Knight pass](CODEX-AVATAR-KNIGHT-REF.md). The boy presets in Avatar Studio keep the names Blindfold Sorcerer, Rookie Sorcerer, Curse King and Black Swordsman. The models follow the existing BITE outfit brief and base proportions.

| Preset | Model changes | Render |
| --- | --- | --- |
| Blindfold Sorcerer | Asymmetric white spikes, contoured blindfold with a knot, high-collar navy coat with cuff and seam accents | [Four views](../../.cache/special-outfits/final-gojo.png) |
| Rookie Sorcerer | Short forward rose hair with dark sides, red hood and front insert, brass buttons and red sneakers | [Four views](../../.cache/special-outfits/final-yuji.png) |
| Curse King | Swept-back crop, sharper red eyes, secondary eyes and tapered face markings, crossed robe collar, pleats and tied sash | [Four views](../../.cache/special-outfits/final-sukuna.png) |
| Black Swordsman | Swept black fringe, tapered nape, extended coat opening with silver trim and a two-tone back accessory | [Four views](../../.cache/special-outfits/final-kirito.png) |

## Changed files and contracts

- `scripts/avatar/special_hair.py`, `faces.py` and `special.py` build the four revised looks.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` and `bite-avatar-v3.json` contain the rebuilt bundles and checksums.
- `backend/app/modules/club/avatar_catalog.py` assigns garment and accessory accents through existing materials. The Rookie preset uses the existing custom color support for its shoes. `apps/client/src/avatar/resolveLook.ts` applies the dark undercut per hair mesh.
- The backend preset and client catalog tests cover the new preset color and layered tints. API response shapes, database, permissions, dependencies and outfit-code indices are unchanged.

## Actual verification

| Check | Result |
| --- | --- |
| Build and manifest checks | Boy 9,761,784 bytes and 235,655 triangles. Girl 9,377,496 bytes and 225,595 triangles. Both are under 10 MB and 260,000 triangles. SHA-256 hashes match. The Lightning Knight mesh attributes, indices and face-atlas cells match the preceding build. |
| Pose and targeted geometry checks | Both rigs pass floor contact and hand-to-head clearance. Local assertions cover blindfold position, the hair silhouettes and the back accessory. Reviewed four-angle Idle and Wave renders in Chromium. |
| Backend | Full pytest run passed 752 tests with one Starlette deprecation warning. Ruff passed on the changed backend files. |
| Client | Typecheck passed. ESLint had 0 errors and 24 warnings. All 141 unit tests passed. |
| Browser Avatar Studio | At 390 × 844, selected, rendered, saved and read back all four boy presets using a synthetic account and isolated SQLite. Native-device checks and garment collision checks in every pose were not run. |

The tracked Python and JS/TS source measurement used for the preceding pass is 68.32% Python, compared with 68.30% before this pass. The course grading definition has not been confirmed.

## Integration and review

Open **Profile → Customize avatar → Body → Boy → Outfits** and choose one of the four presets. The new assets use the existing hairstyle, garment and accessory IDs. Existing saved avatars pick up the revised meshes. Select the Rookie Sorcerer preset again to apply its new shoe color to a previously saved look.

The branch-level scope gate against `origin/main` reports pre-existing shared paths outside these avatar assignments. See the [scope report](../../.cache/special-outfits/scope.log).

## PR description draft

**Title** Polish four boy Special outfits in Avatar Studio

Refine hair, faces, garments and accessories for the four existing boy presets and regenerate the two avatar bundles. Keep existing item IDs and portable codes. Verify each preset through Studio selection, rendering and persistence.
