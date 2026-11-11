# SHARED-AVATAR-SHAPE-PASS-PY Handoff — readable body shapes and props

**Owner:** Coordinated Social + Together; lead Claude Code  
**AI agent:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct task, no Issue or PR created  
**Base:** `46b1f797614ab04d966f4d207de28013ec5ea970`  
**Date:** 2026-11-08  
**Status:** Ready for review

**Scope and approval:** [Full task assignment](../agent-prompts/CODEX-AVATAR-SHAPE-PASS.md),
[Avatar v2 / Accessories v1 contract](../features/SHARED-AVATAR-V2.md).
Prior handoffs: [v2 Python](SHARED-AVATAR-V2-PY.md),
[accessories Python](SHARED-AVATAR-ACCESSORIES-PY.md).

## Summary

Made width/head/proportions clearly distinguishable in fixed-frame 140 px renders.
Female geometry has narrower shoulders/arms, a defined waist, wider hips, a softer
jaw and longer lashes on all four face textures. Male geometry has broader shoulders
and a squarer lower jaw. Skin, sleeves and the held prop share the body-specific arm
fit; torso and lower clothing share the body-specific hip profile.

Bubble tea is approximately 1.6 times larger, upright in the resting hand, ahead of
the mitten, with a larger lid, pearls and a longer visible straw. It follows the hand
and tilts with Wave/Cheer/Sit as required by the existing rigid attachment contract.
The backpack has a wider/deeper pack and straps wrapping over both shoulders onto
the front of the torso, visible from the 3/4 review view.

Added catalog `body_types[i].default_hair`: male `short`, female `bob`. Server defaults
and legacy conversion behavior remain male/short, preserving compatible explicit
legacy hair. Client consumption of this new field belongs to Claude Code.

No dependency, migration, saved-data mutation, external service, client implementation
edit, review-renderer edit, commit, stash, reset or branch switch was performed.
Source/asset startup snapshots: `/tmp/bite-avatar-shape-baseline/`.

## Plan and completion

Used existing Python/Pillow geometry and GLB generation, retaining all exported names.
The explicit task supplied the approved design and allowed paths; implementation
planning was recorded here and executed inline without additional agents.

- [x] Capture and inspect before sheets; snapshot allowed sources/assets.
- [x] Add failing generated-geometry and catalog tests for the review findings.
- [x] Adjust generator, checks and catalog; regenerate allowed bundled artifacts.
- [x] Inspect after sheets and fixed-frame 140 px slider/prop/pose comparisons.
- [x] Run full backend pytest, asset/review tests, Ruff, determinism and scope gate.
- [x] Update API/OpenAPI; record results and prepared PR description.

## Changed files

- `scripts/avatar/v2_character.py`: larger shared morph ranges; body-specific torso,
  hips, arms and jaw; clothing uses the same profiles and arm adjustment.
- `scripts/avatar/v2_writer.py`: body-specific embedded female eyelashes.
- `scripts/avatar/v2_accessories.py`: enlarged/repositioned cup with a grip-height ring,
  visible lid/straw; bulkier pack and shoulder straps.
- `scripts/avatar/v2_validation.py`: measure shoulders and horizontal head diameter;
  enforce requested 1.25/1.25/1.20 thresholds at all nine settings of the other sliders;
  expand seated cloth checks from three diagonal settings to all 27 combinations.
- `scripts/avatar/v2_accessory_validation.py`: independent reference morphs updated;
  pack-only back clearance stays strict while straps may extend onto the front.
- `scripts/test_avatar_asset.py`: seven additional cases, covering actual generated
  shoulder/head/leg extents, body silhouette/jaw/lash differences, cup/pack geometry
  and fixed-frame 140 px visibility for both bodies. Existing corruption checks retained.
- `backend/app/modules/club/avatar_catalog.py`: typed `BodyTypeOption.default_hair`.
- `backend/tests/test_avatar_v2.py`: assert serialized defaults and male/short no-row value.
- `apps/client/assets/avatar/bite-avatar-v2-{male,female}.glb`, manifest and 18 affected
  PNG icons: generated artifacts. The full 34-icon set and `icons.generated.ts` were
  regenerated; the module and unaffected icons remain byte-identical to startup.
- `docs/API.md`, `docs/openapi.json`: additive catalog default documentation/schema.
- This handoff. No changes to `scripts/avatar_review/**` or `scripts/test_avatar_review.py`;
  startup/final SHA256 comparison confirms those files are unchanged.

## API / schema / contract impact

Existing routes, appearance fields, model/catalog versions, code formats and storage
are unchanged. OpenAPI comparison against the startup snapshot: no path-body changes;
only new `BodyTypeOption` and the `WardrobeCatalog.body_types` reference differ.
Each body-type entry now includes `default_hair`, constrained to `short` or `bob`.
It is selection metadata and does not override a user's submitted hair choice.

Both assets retain the original ordered mesh/material/joint/attachment/morph/clip
names. Neutral height stays 1.25 m, units stay meters, and outlines remain paired.
Existing authorization, exact-height redaction, revisions and saved outfits are untouched.

## Actual verification

Interpreter: repo-root `.venv/bin/python` throughout.

- `timeout 20 .venv/bin/python -m pytest backend/tests/test_avatar_v2.py -k catalog_and_default -q`:
  **timed out, exit 124**, during TestClient setup in this sandbox.
- `PYTHONPATH=/tmp:backend .venv/bin/python -m pytest -p bite_avatar_test_runtime backend/tests -q`:
  **445 passed, 1 warning in 123.56 s**. Log: `/tmp/bite-avatar-shape-backend-full.log`.
  Warning is the existing Starlette/AnyIO BlockingPortal deprecation.
  The already-existing `/tmp/bite_avatar_test_runtime.py` uses `os.pipe` for asyncio
  self-wakeup because the sandbox blocks socketpair wakeups, as documented in prior
  handoffs. It changes no repository tests, app behavior or authorization checks.
- `.venv/bin/python -m pytest scripts/test_avatar_asset.py scripts/test_avatar_review.py -q`:
  **60 passed in 112.63 s**: 46 asset cases and 14 unmodified review cases.
  Log: `/tmp/bite-avatar-shape-assets-review-full.log`.
- `.venv/bin/python -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py scripts/test_avatar_asset.py scripts/avatar_review scripts/test_avatar_review.py`:
  **passed**, `/tmp/bite-avatar-shape-ruff.log`.
- `.venv/bin/python scripts/check_character_asset.py apps/client/assets/avatar/bite-avatar-v2-male.glb`
  and female equivalent: **passed**. Reports:
  `/tmp/bite-avatar-shape-final-{male,female}-check.json`.
- Two independent fresh generator runs: **all 38 outputs byte-identical**, also
  byte-identical to bundled GLBs/manifest/34 icons/static icon module. Manifest names
  and order were compared with startup. Report: `/tmp/bite-avatar-shape-determinism.json`.
- `.venv/bin/python scripts/export_openapi.py`: **passed**; focused schema comparison above.
- `.venv/bin/python scripts/check_scope.py --owner social --base origin/main`:
  **failed** for the existing mixed/shared workspace (4,802 changed paths), including
  unrelated skills/client work. Log: `/tmp/bite-avatar-shape-scope.log`. No exemptions,
  ownership changes, file deletions or alternative diff base were used. Review this
  handoff's exact task files before staging; the whole-tree gate is not task approval.

Test-first evidence: five new geometric cases failed on the original generator and
catalog serialization failed for missing `default_hair`. Both fixed-frame tests also
failed when run against the saved original GLBs, then passed with the new GLBs.
The initial expanded asset run exposed a grip sampling failure and the stale bundled
assets; adding a ring at the real cup grip and regenerating resolved them. Final runs
have no test failures.

### Asset measurements

Minimum 0-to-100 ratio over all nine combinations of the other two sliders:

| Measurement | Male | Female | Required |
| --- | ---: | ---: | ---: |
| Shoulder width | 1.70270 | 1.70270 | 1.25 |
| Horizontal head diameter | 1.44660 | 1.44660 | 1.25 |
| Leg length | 1.50000 | 1.50000 | 1.20 |

Fixed-frame 140 px tests independently enforce at least 25% rendered shoulder/head
width difference and visible cup/backpack pixels in the 3/4 view. Each body passes
16,200 torso-layer comparisons, 5,832 lower-layer comparisons, 19,440 seated-fabric
samples and 15,849 accessory clearance samples. Posed attachment samples: male 73,386,
female 72,414, across all 27 slider combinations and all Idle/Wave/Cheer/Sit keyframes.

| Body | Bytes | Triangles before outlines | SHA256 |
| --- | ---: | ---: | --- |
| male | 2,327,020 | 11,104 | `3812bbaa41cdd8d1a5fbc213b82689c624a0398401bd50efc7380c0f8f912b4d` |
| female | 2,327,240 | 11,104 | `61ded9b2bccb22c0030b705e2c74ab40a67c6f5bad09debd239b84fdd39d5b97` |

Both remain below 2.5 MB and 15k triangles before outlines.

### Visual evidence and reproduction

The required `.venv/bin/python scripts/avatar_review/sheet.py --out .cache/avatar-review --size 140`
completed successfully and both output sheets were inspected. Before assets were changed,
the same tool rendered into `.cache/avatar-review/before/`.

- Before: `.cache/avatar-review/before/sheet-{male,female}.png`.
- After: `.cache/avatar-review/sheet-{male,female}.png`, copied to
  `.cache/avatar-review/after/sheet-{male,female}.png`.
- Supplemental before/after: `.cache/avatar-review/{before,after}/fixed-{male,female}-140.png`.
  These use the review renderer's existing `frame=(0, .66, 1.25)` API at 140×175,
  including individual sliders, props in all four poses and all-low/all-high seated
  combinations. `/tmp/bite-avatar-shape-review.py` reproduces these diagnostics.
- The standard sheet auto-fits tiles and assigns `body_type` onto the male server default;
  therefore its female default tile still has short hair. The fixed-frame female sheet
  explicitly uses the catalog's bob default without editing the lead-owned renderer.

These are actual textured/skinned GLBs rendered in software, not GPU/device acceptance.

## Integration notes, limits and follow-up

Regenerate with:
`.venv/bin/python scripts/avatar/generate_avatar.py --out apps/client/assets/avatar --icons-module apps/client/src/avatar/icons.generated.ts --force`.
No new setup is needed. Claude Code can consume `default_hair` when the body selector
changes; all existing explicit hair styles remain valid for either body.

**Not run:** client TS typecheck/lint/unit/e2e/export, browser/WebGL/native/device
acceptance, exhaustive between-keyframe GPU collision testing, or TA grading verification.
No client implementation or dependency changed. Geometry/raster checks cover sampled
slider combinations and keyframes; they do not prove every continuous animation frame.
Affected-owner visual review remains required before integration. No merge/Issue completion
or whole-project completion percentage is claimed.

Maintained-source measurement using `scripts/source_metrics.py` scope, excluding the generated
static icon module: task-start source substituted into the current tree is 64.52% Python
by nonblank lines / 44.65% by bytes; final is 21,168 / 32,713 lines = **64.71%**, and
998,531 / 2,224,420 bytes = **44.89%**. This before comparison holds concurrent non-task
files at their final state, rather than pretending to be an isolated historical snapshot.
Report: `/tmp/bite-avatar-shape-source-metrics.json`. The TA grading definition is unverified;
this is an engineering measurement, not a coursework-compliance claim.

## Security/privacy notes

No changes to identity, authorization, private images, precise location, secrets or
credential handling. Only original generated assets and disposable test fixtures were
used. Catalog metadata is server-owned; no user data or saved database was changed.
No network or paid/cloud service was needed.

## Prepared PR description

**Title:** Make avatar body sliders, body types and held props readable

Increase width/head/proportions ranges and distinguish male/female torso, shoulder,
hip, jaw and face-texture geometry while keeping shared clothing and attachment
contracts. Enlarge bubble tea with a visible lid/straw and add a bulkier backpack
with shoulder straps. Add catalog `default_hair` metadata (male short, female bob)
while retaining server/legacy defaults and all exported GLB names.

Validation: 445 backend tests (documented sandbox asyncio adapter), 46 asset tests,
14 review tests, Ruff, both asset validators and 38 byte-identical generated outputs
pass. Before/after 140 px sheets inspected. No dependency or migration; GLBs stay
below 2.5 MB. Scope gate flags the pre-existing mixed tree; client/device and owner
visual review remain pending. No commit or merge performed.
