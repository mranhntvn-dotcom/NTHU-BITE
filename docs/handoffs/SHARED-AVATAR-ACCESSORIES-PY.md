# SHARED-AVATAR-ACCESSORIES-PY Handoff — six original wearable props

**Owner:** Coordinated Social + Together; lead Claude Code  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct assignment, no Issue or PR created  
**Base commit:** `46b1f797614ab04d966f4d207de28013ec5ea970`  
**Date:** 2026-11-08  
**Status:** Ready for review  
**Scope and approval:** [Exact task assignment](../agent-prompts/CODEX-AVATAR-ACCESSORIES-PY.md),
[binding Accessories v1 contract](../features/SHARED-AVATAR-V2.md#accessories-v1-leader-request-2026-11-08-at-least-one-item-per-category),
[prior Python handoff](SHARED-AVATAR-V2-PY.md).

## Summary

Implemented cap, round glasses, scarf, backpack, belt bag and bubble tea in both
original chibi GLBs, with matching outlines, three ordered morphs, attachment-bone
rigid skinning and generated tintable icons. Added separate male/female body icons.
Python validates the six-item catalog and allows up to four accessories, with one
item per attachment point and catalog-controlled colors. New outfit codes use v3;
existing v2 codes retain their meaning and decode with empty accessories.

No migration, network access, dependency addition, saved-data upgrade, client
implementation edit, commit, stash, reset or branch change was performed. Existing
mixed work and simultaneous client work were preserved. Source snapshots taken
before editing are in `/tmp/bite-avatar-accessories-baseline/`.

## Plan and changed files

Executed the smallest extension of the existing v2 system: first failing API/code
tests, then shared catalog/codec validation, failing asset tests, procedural props,
attachment/clearance validation, generation, documentation and full verification.
Dependencies remain Python stdlib, existing FastAPI/Pydantic and Pillow.

- `backend/app/modules/club/avatar_catalog.py`: typed accessory catalog/equipment,
  six palettes and shared item/point/color/uniqueness/four-item validation.
- `backend/app/modules/club/outfits.py`: v3 encoding, bounded v2/v3 decoding and
  canonical padding/entry validation. Existing CRUD and private JSON slots reused.
- `backend/tests/test_avatar_accessories.py`: 21 API/codec cases, including all
  accessory orders of lengths 0–4, every catalog color, revision conflicts,
  public height redaction, invalid-request no-write checks and outfit persistence.
- `backend/tests/test_avatar_v2.py`: updated catalog expectations.
  `backend/tests/test_outfits.py`: froze a real v2 fixture for bit-corruption checks;
  retained the existing 300 random v3 outfit/checksum round trips.
- `scripts/avatar/v2_accessories.py`: original rounded prop geometry, glasses rims
  and arms, scarf tails, backpack straps/pocket, bag zipper, cup/lid/straw/pearls.
- `scripts/avatar/v2_character.py`, `v2_writer.py`, `v2_generate.py`, `v2_icons.py`:
  append props/materials and generate eight new icons from actual geometry.
- `scripts/avatar/v2_accessory_validation.py`, `v2_validation.py`: independent
  reference morphs, rigid skin/material/bind-transform checks, forward kinematics,
  cap/hair clearance and prop placement checks. Existing fabric checks retained.
- `scripts/check_character_asset.py`, `scripts/test_avatar_asset.py`: expanded icon
  contract and attachment/morph/pose corruption tests. The pre-existing invisible
  width test now damages only Body/Body__outline so it reaches its intended check.
- `apps/client/assets/avatar/bite-avatar-v2-{male,female}.glb`, `bite-avatar-v2.json`,
  `icons/{cap,glasses,scarf,backpack,belt_bag,boba,body_male,body_female}.png` and
  `apps/client/src/avatar/icons.generated.ts`: deterministic generated artifacts.
- `docs/API.md`, `docs/openapi.json`: accessory contract and codec documentation.
  Compared with the startup snapshot, OpenAPI path bodies are unchanged; only
  AccessoryCatalog, Appearance, AppearanceInput, Outfit and the two new schemas
  AccessoryItem/EquippedAccessory differ.
- This handoff, including the prepared PR description below.

`backend/app/modules/club/wardrobe.py` needed no change: its existing response,
revision and slot-preservation paths consume the shared validation automatically.

## API / schema / shared-contract impact

Routes and catalog/appearance model version remain v2. `accessories.items` now
contains entries with id, point, label, collection, mesh, icon, colors and description.
Appearance and portable outfits accept `{item, color, point}` entries. More than four,
duplicate points, wrong points, unknown IDs/colors and extra fields return 422
without changing the avatar revision or saved slots. Empty accessories remain valid.

| Item | Point / bone | Mesh | Recolor material | Colors |
| --- | --- | --- | --- | --- |
| cap | head / head | Acc_cap | AccCap | eight basic colors + purple |
| glasses | face / head | Acc_glasses | AccGlasses | black, brown, gold |
| scarf | neck / neck | Acc_scarf | AccScarf | eight basic colors + purple |
| backpack | back / chest | Acc_backpack | AccBackpack | eight basic colors + purple |
| belt_bag | waist / hips | Acc_beltbag | AccBeltbag | black, navy, amber, purple |
| boba | hand / hand_R | Acc_boba | AccBoba | milk_tea, taro, matcha |

Every prop has a matching `__outline` sibling. Details use `AccessoryAccent`.
Catalog index and color order are append-only. V3 has 105 significant payload bits:
the original 77-bit layout with version 3, then four item3/color4 pairs in the user's
selected order. Empty trailing pairs are zero. Fourteen payload bytes plus CRC16
become 28 uppercase Crockford digits in seven groups: **39 characters** including
`BITE-` and separators. Unknown version/index, nonzero padding, gaps, duplicate points,
bad checksum and aliases are rejected. V2 remains 29 characters with its original
77-bit layout and checksum. Existing saved v2 codes are not rewritten on read.
Codes contain no account, name, height, pose or revision. No database migration.

## Actual tests and results

Interpreter: `/tmp/bite-table-profile-acceptance-py/bin/python` (`$PY` below).

- `PYTHONPATH=/tmp:backend $PY -m pytest -p bite_avatar_test_runtime backend/tests -q`:
  **445 passed, 1 warning in 168.16 s**. Full log:
  `/tmp/bite-avatar-accessories-backend-full.log`. Warning: existing upstream
  Starlette/AnyIO BlockingPortal deprecation.
- `$PY -m pytest scripts/test_avatar_asset.py -q`: **39 passed in 60.60 s**.
  Final log: `/tmp/bite-avatar-accessories-assets-final.log`.
- `$PY -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py scripts/test_avatar_asset.py`:
  **passed**.
- Two independent generator runs into `/tmp/bite-avatar-accessories-final-agr1w8zi`
  and `/tmp/bite-avatar-accessories-final-47zj9ooy`: **all 38 files byte-identical**
  (2 GLBs, manifest, 34 PNGs and generated TS module), also identical to bundled files.
  Generator overwrite refusal remains covered by the asset suite.
- `$PY scripts/check_character_asset.py apps/client/assets/avatar/bite-avatar-v2-male.glb`
  and the female equivalent: **both passed**. Reports:
  `/tmp/bite-avatar-accessories-{male,female}-check.json`.
- Per body, **74,844 posed attachment vertex samples** and **15,849 clearance
  samples** passed. Includes all 27 combinations of 0/50/100 slider values, all
  keyframes of Idle/Wave/Cheer/Sit, props and hulls, and cap clearance across all six
  hairstyles. Retained torso/lower-layer and seated-fabric checks also passed.
- Eight new icons have opaque silhouettes at 100 px; all 34 icons are transparent
  128×128 RGBA. Pillow geometry previews were inspected at
  `/tmp/bite-avatar-accessories-review.png`. This is CPU diagnostic evidence,
  not browser/WebGL or physical-device acceptance.
- Focused API run: **93 passed**. Test-first run before implementation: **10 failed,
  11 passed**, with missing accessory catalog/persistence/v3 support as expected.
  Initial asset tests failed for the missing props/icons. A separate mesh-node
  translation regression failed before adding the identity-bind check.
- Additional compatibility check using the saved, unmodified pre-change v2 encoder:
  **500 randomized original-v2 codes decoded identically**.
- `$PY scripts/export_openapi.py`: **passed**, with schema/path comparison above.
- `$PY scripts/check_scope.py --owner social --base origin/main`: **failed**, because
  it includes the existing mixed/shared tree (4,794 changed paths), including skills
  and concurrent client work. Log: `/tmp/bite-avatar-accessories-scope.log`. No scope
  exemption, misleading base or ownership-policy modification was used.
- `$PY scripts/source_metrics.py --output /tmp/bite-avatar-accessories-source-metrics.json`:
  **passed its nonblank-line threshold** at 63.91% Python; Python byte share 43.94%.
  This engineering tool includes maintained first-party source/tests/tooling, prunes
  dependencies/caches/skills and is not the unverified TA grading definition.

The sandbox still rejects local `socketpair.send` with EPERM (verified this turn).
Normal TestClient wakeups cannot function here. The already-existing, temporary
`/tmp/bite_avatar_test_runtime.py` replaces only asyncio's self-wakeup socketpair
with `os.pipe`, as documented in the previous handoff. No app behavior, repository
test expectation or authentication check is bypassed. The full backend run above
uses that adapter; an unadapted full run was not repeated.

The first full asset run had 38 passes and one expectation mismatch: zeroing every
width morph was correctly rejected by the new accessory check before the old test's
expected body-visibility error. After narrowing that test's damage to the body, the
full rerun passed all 39. No failures remain in the final runs.

## Asset results

| Body | Bytes | Triangles before outlines | SHA256 |
| --- | ---: | ---: | --- |
| male | 2,208,968 | 10,504 | 4bc26f57572bad9543764ef60cfd6ce4b25816439469130beb23b0026c720cd6 |
| female | 2,208,976 | 10,504 | 921684bfcc4fce239e3e363f89f0269d23c1ac80f80cdbff98d6a42b659a83e2 |

Both remain below 2.5 MB and 15k triangles before outlines, with identical named
contracts: 66 meshes, three morphs, 20 joints, six attachments and four clips.
The cap crown accommodates the bun and upper ponytail; the glasses arms clear the
head. Generated v1 artifacts and all unrelated authored files remain intact.

## Integration notes / known limits / human follow-up

- Claude Code owns the concurrent Studio/renderer changes. Use catalog `point`,
  select at most four entries, recolor by the materials above and mirror selection
  to each outline. Both body icons and six accessory icons are in ITEM_ICONS.
- Support the new 39-character code in the interface; continue accepting old
  29-character codes. Applying a decoded outfit retains the owner's height.
- **Not run:** client typecheck/lint/unit/e2e/export, browser/WebGL/native rendering,
  physical-device acceptance, between-keyframe GPU interpolation or TA grading
  verification. Client visual acceptance and affected-owner review remain with
  the lead. Automated geometry checks do not establish every accessory/clothing
  combination's GPU appearance.
- Shared-tree scope checking cannot approve the mixed workspace. Review this task's
  exact allowlist and concurrent client changes before staging an integration PR.
  No merge, push, commit or Issue completion was performed.

## Security/privacy notes

Catalog IDs, points and colors remain server-authoritative. The same validator
protects avatar saves, outfit saves and decoded codes. Inputs are bounded and fail
without partial writes. Existing owner authentication, canonical public/lobby gates,
exact-height redaction and saved-slot isolation remain in force. Only original local
generated assets were used; no private photos, precise locations or secrets were read
or placed in assets/codes. CRC16 detects corruption; codes are public visual choices,
not authentication tokens.

## Prepared PR description

**Title:** Add six avatar accessories and backward-compatible outfit code v3

The wardrobe now offers a cap, round glasses, scarf, backpack, belt bag and bubble
tea. Python enforces up to four items with one per point and catalog colors. Both
chibi bodies include rigidly skinned, morphed props and outlines; eight generated
icons cover the props and body selectors. New 39-character v3 outfit codes retain
accessories while existing v2 codes still decode. No migration or new dependency.

Validation: 445 backend tests, 39 asset tests, Ruff, both asset checkers, 500 original
v2-code compatibility fixtures and byte-identical double generation all pass. Backend
tests require the documented sandbox-only asyncio pipe adapter. Client/GPU/device
acceptance and affected-owner review remain pending; the scope gate flags the
pre-existing mixed working tree.
