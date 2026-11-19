# CODEX-AVATAR-KNIGHT-REF — Lightning Knight model

**Owner** Shared Avatar  
**Agent** Codex  
**Branch** `feature/ui-avatar-special`  
**Date** 2026-11-19  
**Status** Model and Avatar Studio preset ready for review.

The leader directly requested the Asuna model from the [team turnaround sheet](../../Refs/Asuna.png) and supplied `asuna.glb`. This pass starts at `9a37efb` and covers the asset work in the [task brief](../agent-prompts/CODEX-AVATAR-KNIGHT-REF.md). The supplied Tripo file is a single untextured, unrigged mesh. It was rendered locally to compare the silhouette. The delivered model geometry comes from the BITE Python generator and uses the existing BITE body and rig.

## Changed files

- `scripts/avatar/special_hair.py` builds the slightly asymmetric fringe with curved overlapping locks, flared long hair and three-strand temple braid with a half-up tail.
- `scripts/avatar/special.py` shapes the chest plate, sleeve bands, waist tab, pleated mini skirt, open panels, socks, boots and scabbard.
- `scripts/avatar/faces.py` draws the Knight's almond-shaped eyes, warm tapered lashes, tintable iris with a brighter lower gradient, brows and smile.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` and `bite-avatar-v3.json` contain the rebuilt bundles and their checksums.
- `backend/app/modules/club/avatar_catalog.py` and `outfits.py` publish the five Special faces, complete preset choices and the Knight's matching socks, boots and scabbard colors. Legacy outfit codes retain their catalog indices.
- `apps/client/src/api/character.ts` and `apps/client/src/avatar/` apply, display and resolve the full look in Studio. The Knight's braid tie follows the selected hair color.
- Avatar API and client tests cover mesh resolution, preset saves, compatible outfit codes and read handling for retired markings. `docs/API.md` and `docs/SCHEMA.md` record the catalog and saved-look behavior.

The [standalone GLB](../../.cache/knight-ref/lightning-knight.glb) includes the assembled preset, its colors, three embedded textures, a 20-joint rig and four animation clips. The GLB and [export recipe](../../.cache/knight-ref/export_knight.py) are local review artifacts. See the [face close-up](../../.cache/knight-ref/final-closeup.png), [four-angle turnaround](../../.cache/knight-ref/standalone.png) and [Studio preset](../../.cache/knight-ref/studio-preset.png). [Previous face](../../.cache/knight-ref/before-closeup.png) and [supplied mesh](../../.cache/knight-ref/sample.png) renders are available for comparison.

## API, schema and privacy

The existing wardrobe API adds preset face, eye and skin selections and the matching Special items. The avatar write shape and database schema are unchanged. New saves reject retired `curse_marks` while existing appearances, saved slots and outfit codes omit it on read. The original code indices and canonical validation remain in use. Integration checks used synthetic accounts and a separate local SQLite database. The supplied GLB is outside the tracked changes.

## Verification

| Check | Result |
| --- | --- |
| Avatar generator and manifest validation | Boy 9,729,416 bytes and 235,396 triangles. Girl 9,342,660 bytes and 225,293 triangles. Both meet the 10 MB and 260,000 triangle limits. Manifest checksums and mesh names match. |
| Standalone GLB | 1,856,572 bytes and 38,910 triangles. Chromium loaded the seven-part assembled model with its embedded colors and textures. |
| `scripts/avatar/check_poses.py` | Passed floor contact and hand-to-head clearance on both rigs. |
| Local geometry assertions | Passed panel length, hem details and lower hair silhouette checks on both bodies. |
| `pytest -q scripts/avatar/test_textures.py` | 46 passed. |
| Backend `pytest -q` | 752 passed with one Starlette deprecation warning. Changed backend files passed Ruff. |
| Client typecheck, lint and tests | Typecheck passed. Lint had 0 errors and 24 warnings. All 141 unit tests passed. |
| Chromium visual and Studio review | Inspected the face from front, three-quarter and side and the whole look from four angles. At 1100 px and 390 px, selected Lightning Knight, rendered WebGL, used Undo, saved the full preset and reopened it. Native devices were not tested. |

The local measurement counted nonblank tracked Python and JavaScript/TypeScript source lines in `apps/client`, `backend`, `scripts` and `ml`, excluding files named `*.generated.*`. Python changed from 68.24% to 68.30% using that scope. The course grading definition has not been confirmed.

## Integration and review

Open **Profile → Customize avatar → Body → Girl → Outfits → Lightning Knight**. The preset applies peach-toned hair, amber eyes, the Knight face, skin, dress, socks, boots and scabbard to the draft. Use **Save avatar** to persist the look. The standalone model uses BITE body proportions. Skirt clearance in Sit remains a visual limitation.

The scope gate against `origin/main` flags shared files already present on the branch. Review this task's asset and handoff diff against `9a37efb` alongside the [full branch scope report](../../.cache/knight-ref/scope.log).

## PR description draft

**Title** Refine the Lightning Knight avatar from the team turnaround sheet

Refine the Lightning Knight silhouette, fringe and face from the team references. Rebuild the two-body assets and wire the complete preset into Avatar Studio along with the Special face catalog. Preserve old outfit codes when retiring the former marks accessory. Both bundles meet the size and triangle budgets. Backend and client suites pass, and Chromium verified selection, undo and persistence.
