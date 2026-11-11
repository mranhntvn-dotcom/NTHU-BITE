# SHARED-AVATAR-V2-PY Handoff — chibi assets and private saved outfits

**Owner:** Coordinated Social + Together; lead Claude Code  
**AI agent:** Codex  
**Assignment:** Leader-approved direct task, no Issue; no commit or PR  
**Branch / base:** Existing `feature/accounts-together-reform`, HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`  
**Date:** 2026-11-08  
**Status:** Ready for review; one stale out-of-scope test needs scope approval  
**Approved contract:** [SHARED-AVATAR-V2](../features/SHARED-AVATAR-V2.md)  
**Allowed paths:** [Exact task prompt](../agent-prompts/CODEX-AVATAR-V2-PY.md)

## Summary

Implemented the Python/server and generated-asset half: two original chibi bodies,
strict Appearance v2 and catalog, v1/robot read/PUT conversion, private three-slot
outfits, deterministic share codes, icons and validation. Lobby appearances use v2
through the existing imported public helper. Exact height is redacted and saved
outfits are never embedded in owner/public/lobby Appearance responses.

Existing immediate writes and optimistic avatar revisions remain. No migration,
new dependency, external service, network access, authentication change or client
implementation edit was introduced. The client is concurrently owned by Claude Code.
Original implementation/API/test files were copied to
`/tmp/bite-avatar-v2-py-baseline/` before server edits. V1/robot assets remain intact.

## Changed files

- `backend/app/modules/club/avatar_catalog.py`: typed v2 catalog/models, layered rules,
  defaults and conversion; retained strict v1 request validation for compatibility.
- `backend/app/modules/club/wardrobe.py`: includes outfit router, accepts v2/v1/robot,
  preserves private slots on avatar writes and strips slots before response construction.
- `backend/app/modules/club/outfits.py`: owner-only CRUD, shared catalog validation,
  versioned compact encoding, checksum and bounded decoding. Reuses the wardrobe router;
  `backend/app/main.py` was not edited.
- `backend/tests/test_avatar_v2.py`, `test_outfits.py`: 72 new API/codec cases, including
  300 deterministic random valid code round trips and tampering checks.
- `backend/tests/test_avatar_v1.py`: only v2 response/default expectations adapted;
  legacy PUT validation cases retained. `test_party_lobby.py`: v2/slot privacy assertions.
- `scripts/avatar/generate_avatar.py`: v2 default, retained `--version 1` path;
  `--icons-module` and `--previews` options.
- New `scripts/avatar/v2_character.py`, `v2_writer.py`, `v2_generate.py`, `v2_icons.py`,
  `v2_validation.py`: original geometry, skinning, morphs, expressions/prints, hulls,
  clips, deterministic GLB/manifest/icons, depth-buffered Pillow previews and checks.
- `scripts/check_character_asset.py`: v2 dispatch/manifest checks; v1/robot checks retained.
  `scripts/test_avatar_asset.py`: 31 cases, including the original nine v1 cases.
- `apps/client/assets/avatar/bite-avatar-v2-{male,female}.glb`, `bite-avatar-v2.json`,
  26 PNGs in `icons/`; generated `apps/client/src/avatar/icons.generated.ts` only.
- `docs/API.md`: focused avatar/outfit hunks. `docs/openapi.json`: regenerated from app.
  Path-body changes against the task baseline are limited to PUT-avatar and three
  outfit paths; shared Appearance/catalog schemas update in place, including the lobby.
- This handoff. Six optional previews are in `.cache/avatar-v2/`.

## API and storage

The catalog has male/female bodies; width/head/proportions; six skins, four faces,
six hair styles, five hair colors; 16 clothing items across five slots; eight basic
colors and NTHU purple/white/black. Attachments are advertised but accessories are empty.
Default: male, 170 cm, sliders 50, smile, short black hair, white tee/shorts/sneakers,
no outerwear, Idle. Derived normalized height is 45.

V2 PUT omits model_id/body.height and includes revision. Dress excludes top/bottom;
otherwise both are required. Shoes are mandatory, outer optional. Unknown IDs/colors,
extra fields, invalid integers and nonempty accessories return 422. Sit is never stored.
Legacy rows convert on read without writes; accepted legacy saves persist v2. Existing
canonical profile/block/restriction and lobby membership gates remain authoritative.

Outfit routes are GET `/club/outfits`, PUT/DELETE `/club/outfits/{slot}` and POST
`/club/outfits/decode`. Three slots stay inside `character_profiles.appearance` JSON.
Writes acquire BEGIN IMMEDIATE before reading and replacing JSON, preserving other
slots and avatar fields. Avatar saves likewise preserve slots. Another account cannot
select or mutate the owner's slots. Names are 1–30 characters and nonblank.

Codes are 29-character `BITE-XXXX-XXXX-XXXX-XXXX-XXXX` uppercase Crockford strings.
77 payload bits encode version 2, body type, three sliders, catalog indices and five
item/color pairs; ten payload bytes plus CRC16. Leading padding, unknown version/indices,
invalid combinations, aliases, checksum errors and oversized strings are rejected.
Codes contain no identity, name, pose, revision or exact/normalized height. An Outfit
model forbids those fields and uses the same appearance catalog validator.

## Actual verification

Interpreter: `/tmp/bite-table-profile-acceptance-py/bin/python` (abbreviated `$PY`).
The sandbox denies local socketpair.send with EPERM, confirmed by a direct socketpair
probe. Normal TestClient setup cannot wake its event loop. The previously supplied
`/tmp/bite_avatar_test_runtime.py` substitutes os.pipe for only asyncio wakeups; it
changes no repository code, app checks or test expectations.

- `timeout 20 $PY -m pytest backend/tests -q`: **timed out**, exit 124 during setup.
  Earlier unadapted focused run also timed out at 25 seconds.
- `PYTHONPATH=/tmp:backend $PY -m pytest -p bite_avatar_test_runtime backend/tests -q`:
  **418 passed, 1 failed, 1 warning in 117.40 seconds**. Full log:
  `/tmp/bite-avatar-v2-backend-final.log`. The upstream Starlette/AnyIO deprecation
  warning is unchanged. The sole failure is described below, not concealed.
- `$PY -m pytest scripts/test_avatar_asset.py -q`: **31 passed in 24.04 seconds**.
  Log: `/tmp/bite-avatar-v2-assets-final.log`.
- `$PY -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py
  scripts/test_avatar_asset.py`: **passed** on the final source.
- Generator ran independently into `/tmp/bite-avatar-v2-final-y57za7ev` and
  `/tmp/bite-avatar-v2-final-jte3pjgr`: **all 30 files byte-identical**, also identical
  to bundled GLBs/manifest/icons/generated TS module. Overwrite refusal/force tested.
- `$PY scripts/check_character_asset.py apps/client/assets/avatar/bite-avatar-v2-male.glb`
  and the female equivalent: **both passed**. Reports:
  `/tmp/bite-avatar-v2-{male,female}-check.json`. Retained v1/robot validation also passes
  within the tooling suite.
- `$PY scripts/export_openapi.py`: **passed**; compared against saved baseline for scope.
- `$PY scripts/check_scope.py --owner together --base origin/main`: **failed** for the
  pre-existing mixed/shared tree. Log: `/tmp/bite-avatar-v2-scope.log`. No exemptions,
  ownership-policy edits or misleading base were used.
- Independent reviewer: **111 API/legacy/lobby tests passed**, **30 asset tests passed** before the additional
  inverse-bind regression;
  additionally expanded seated checks to all 27 independent slider combinations:
  **19,440 posed containment samples per body passed**.
- Pillow previews were inspected. They show continuous hair caps, rounded capped sleeves,
  intact hoodie strings/pocket and gown stoles after depth-buffer and winding corrections.
  These are geometry diagnostics with composited expressions, not GPU screenshot evidence.
- **Not run:** client typecheck/lint/unit/e2e/export, browser/WebGL/native/device acceptance,
  TA grading verification. Those are outside this Python slice or require a human.

### Sole backend failure and permission boundary

`backend/tests/test_table_profile.py::test_wardrobe_owner_revision_and_private_read`
expects the old catalog count (18 instead of v2's 16 minimum items), then two old
`outfit.top` response accesses rather than `clothing.outer`. The file is outside
this task's explicit allowlist. It was left unchanged. Permission was requested
asynchronously to update only those three assertions; no approval was received.
A concrete three-assertion patch is prepared at
`/tmp/bite-avatar-v2-test-table-profile.patch`. The equivalent new v2/compatibility,
privacy and conflict paths pass. Do not label the complete backend suite green until
the owner authorizes that change and the complete suite is rerun.

## Asset results

| Body | Bytes | Triangles before outlines | SHA256 |
| --- | ---: | ---: | --- |
| male | 1,774,784 | 8,504 | acc584c3e549e45b582587464481feafcfdaa8c4341a369b35f91819fc08417f |
| female | 1,774,792 | 8,504 | def6c834e374a13600e2580dc02145372d5d733fcda50a2eca018c8e60aea295 |

Each has 54 meshes (27 plus matching inverted hulls), 20 joints, six attachments,
three ordered morphs and Idle/Wave/Cheer/Sit clips. Neutral Body height is 1.25 m,
feet at zero, +Y up and +Z forward. Sit neutral hip height is 0.40 m; FK verifies
thighs forward, calves down and lap hands. Lower fabric blends hips/thighs/calves.

Actual 0→100 extent ratios: width **1.29885**, head height **1.27273**, leg length
**1.24719**, exceeding 15%/15%/10% requirements. Per body, shipped validation makes
16,200 torso and 5,832 lower-layer comparisons across all 27 slider combinations,
and 2,160 posed fabric samples across all-0/all-50/all-100. Lower layers preserve
at least 10 mm clearance at sampled points. Outlines share skin weights and morphs.
Tests also reject damaged clips, triangles, joints, attachments, hull winding,
insufficient morphs, layer collisions, corrupted manifests and malformed embedded data.

## Integration and client actions

1. Load the body-specific v2 GLB; mesh/material/morph/bone/clip names match between
   bodies. Apply width/head/proportions as slider/100 (asset weights default to 0.5),
   then height_cm/170 for whole-figure scale. Select Face_<id> and Hair_<style> meshes.
2. Select clothing per catalog slot. Pair every visible mesh with its __outline;
   initial visibility is Body plus Body__outline only. Material Outline is single-sided
   with inverted hull winding. Preserve Face/Print alpha-mask textures when restyling.
3. Print top/outer means front Print_top/Print_outer; outer NTHU also uses PrintBack_outer.
   Use Sit only in the lobby; never submit it in an avatar PUT.
4. Use static ITEM_ICONS requires; icon IDs match every catalog item/face/hair option.
5. Applying a decoded/saved outfit changes the draft while retaining owner height.
   Refresh avatar after a first-ever outfit save if the draft had revision 0: creating
   the required profile row establishes revision 1. Further slot writes preserve the
   existing avatar revision. Normal avatar PUT still uses the latest revision.
6. Bundled regeneration (add --force only to replace generated artifacts):
   `$PY scripts/avatar/generate_avatar.py --out apps/client/assets/avatar --icons-module apps/client/src/avatar/icons.generated.ts --previews .cache/avatar-v2`.
   Scratch --out generation stays self-contained. `--version 1` retains the old generator.
7. Inspect six PNGs in `.cache/avatar-v2/`; actual GPU/native appearance, chair scaling,
   cameras and client workflow acceptance remain with Claude Code/human review.

## Review findings

The independent review found seated flared fabric exposing thighs. A failing actual
skinned containment test reproduced it; blended skinning plus knee/waist rings fixed it.
Further geometric failures caught insufficient standing gown clearance and knee exposure;
regressions now pass. Sleeve caps and negative-side lapel/stole winding were corrected;
preview depth buffering removed misleading painter-order holes.

No unresolved Critical/Important review findings remain. The reviewer also found that
zero inverse-bind matrices passed the semantic checker. A new regression failed before
its fix; validation now reconstructs bind-world transforms and verifies their product
with inverse-bind matrices is identity. The tooling suite is 31 tests after this fix;
generated artifacts and hashes did not change. No deferred minor remains.

Review intentionally leaves public normalized height as required by the binding contract;
client/native appearance and chair placement are outside the Python slice. These are not
claims of complete product/device acceptance.

## Deviations and compatible interpretations

- The contract fixes code envelope/version/checksum, not exact packing: chose 29-character
  codes with 77-bit version-2 layout and CRC16; catalog index order is frozen per version.
- Legacy jeans/chinos map to pants and jersey to NTHU tee; old accessories are omitted
  because v2 forbids accessories. Unsupported colors use the item's first catalog color.
- Slot changes preserve existing appearance revision. First slot save creates revision 1
  because the unchanged database constraint forbids revision 0. Empty deletion creates no row.
- Scratch generation writes its static icon module into --out; bundled generation uses
  the explicit allowed --icons-module target. No unlisted client source was edited.
- Empty attachments remain at neutral bind positions while vertex morphs deform. Future
  accessory placement may need morph-relative adjustment; no accessory item ships now.
- Short skirt/dress permit bare knees below their hem; seated coverage tests sample above
  the intended hem. Gown checks extend farther down and its fabric bends at the knees.
- The allowlist prevents updating the stale Table/Profile test without further approval.
  Its complete proposed patch and the actual failing suite result are preserved above.

## Python source measurement

Final snapshot uses `scripts/source_metrics.py`, excluding dependencies, skills, assets,
exports/cache and additionally the generated icons.generated.ts module: **19,906 / 31,742
nonblank maintained source lines = 62.71% Python**. Python is **929,095 / 2,177,667 source
bytes = 42.66%**. Reports: `/tmp/bite-avatar-v2-source-metrics-final.json` and the adjusted
`/tmp/bite-avatar-v2-source-metrics-adjusted.json`. The previous v1 handoff snapshot was
60.92% by lines / 40.14% by bytes; it is historical, not a fresh isolated pre-task baseline
because the client is changing concurrently. No TA-defined compliance percentage is claimed;
the grading definition still needs human confirmation.

## Security and privacy

Actor identity comes only from the existing session. All nested writes forbid extra fields;
items/colors/poses/sliders are server-validated. Codes are portable visual recipes, never
credentials or authorization grants. Decoder checks length before base32 processing. Exact
height and private slots remain excluded from public/lobby appearance. JSON is copied before
redaction and SQLite immediate locks prevent lost read-modify-write updates. No real user
media, database, precise location, secrets or credentials were copied or published.

## Suggested review description

Replace v1 presentation with original locally generated chibi bodies and a layered v2
catalog while preserving strict legacy saves, revision conflicts and public-height privacy.
Add three owner-only saved outfits and portable height-free codes in existing profile JSON.
Validate with 418 passing backend tests plus one disclosed stale out-of-scope assertion,
31 asset tests, Ruff, both GLB validators and byte-identical generation. No migration or
dependency addition. Client/device review and the scoped stale-test correction remain.
