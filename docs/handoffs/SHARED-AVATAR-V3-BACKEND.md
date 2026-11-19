# SHARED-AVATAR-V3-BACKEND Handoff — catalog, validation, migration and outfit codes

**Owner:** Shared avatar; leader/owner-approved direct assignment, 2026-11-10  
**AI agent:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no Issue number; no PR opened  
**Date:** 2026-11-10  
**Status:** Ready for review with verification limitations recorded below

**Owner scope / base commit:** Exact paths in the direct task; existing mixed workspace preserved.
`origin/main` exists at `2ff1ee404043447685448eb9946331c8c1effb26`; no branch switch,
staging, commit, push or merge. Club source and several avatar tests were already untracked.
**Shared changes and approval:** Direct task authorizes the backend avatar modules, named tests,
avatar/wardrobe/outfit sections of `docs/API.md` and this handoff. Binding contract:
[SHARED-AVATAR-V3](../features/SHARED-AVATAR-V3.md). The contract file was not changed.

## Summary

The backend serves the two-body v3 catalog and validates the new faces, eye colours, hair,
seven clothing slots and 22 items. Dress/top/bottom/neck rules and shirt-only ties share one
validator across appearances and outfits. Accessories remain empty. Exact height stays private.

Stored v1/v2 avatars and saved outfit slots convert on read without database writes. Retained
values are body type, skin, hair colour, sliders and owner height; the remaining look resets to
the appropriate body default. V1 build/legs map to width/proportions, missing head to 50, and
missing body type to male. A subsequent avatar or outfit-slot write persists v3 JSON, including
converted saved slots. Existing appearance revisions remain unchanged by slot writes.

New 39-character outfit codes use **code version 7**, independent of catalog version 3.
They encode catalog indices and sliders, with CRC16 and canonical encoding checks; no height,
identity, pose or revision. All older code versions are rejected with the generic existing error.
Legacy saved-slot codes are regenerated for the migrated look on read, preserving name and time.

## Changed files

- `backend/app/modules/club/avatar_catalog.py` — v3 catalog, strict models, validation, defaults,
  v1/v2 conversion and current-format detection.
- `backend/app/modules/club/wardrobe.py` — pass the stored model ID when normalizing appearances;
  persist migrated saved slots on the next avatar save.
- `backend/app/modules/club/outfits.py` — documented v7 layout, strict decoder, saved-slot migration
  and persistence on subsequent writes.
- `backend/tests/test_avatar_v3.py` — catalog/default/frozen-ID checks, invalid inputs, clothing rules,
  revision safety, public height redaction and manifest mesh/material validation.
- `backend/tests/test_avatar_v2.py` — representative v1/v2 stored avatars and saved slots, with and
  without embedded model IDs; reads do not write, subsequent saves persist v3.
- `backend/tests/test_avatar_accessories.py` — nonempty/invalid accessories reject avatar and outfit
  writes without side effects.
- `backend/tests/test_outfits.py` — private three-slot CRUD, input/privacy rules, 1,000 deterministic
  random valid looks, every item colour, checksum/tampering/malformed payloads and frozen code fixtures.
- `docs/API.md` — avatar/wardrobe/outfit sections only.
- `docs/handoffs/SHARED-AVATAR-V3-BACKEND.md` — this handoff and proposed PR description.

No edits to client files, assets, generator, dependencies, schemas, `v2_support.py` or
`together/parties.py`. Parties already imports `Appearance`, which remains available.

## API / schema / shared-contract impact

Existing paths, bearer authentication, profile permissions and revision behavior remain in use.
The approved v3 appearance/catalog shape replaces v2; old v2-shaped PUT requests are not accepted.
Existing strict v1/robot request compatibility remains and produces v3 default looks. Storage remains
`character_profiles.appearance` JSON, with the existing model_id column; no Alembic revision.
`AppearanceInput` continues to omit model_id and derived body.height; responses include both.

Code v7 fields (MSB first): version4, body_type1, width7, head7, proportions7, skin3, face4,
hair_style3, hair_color3, eye_color3, seven global item5/color4 pairs in catalog slot order.
105 payload bits in 14 bytes plus CRC16-CCITT (initial 0xFFFF), 28 uppercase Crockford digits.
Four-bit clothing colours accommodate the ten-colour hoodie palette. Catalog and colour orders
are frozen within code v7. Null item requires colour zero; decoder revalidates every outfit.

## Actual tests and results

- Unit red/green: the initial clothing-rule test failed on the old eyes/slot schema; after the
  implementation, rule, manifest, random round-trip and malformed-code unit tests passed.
- A subsequent regression test failed because slot writes retained the parent v2 appearance;
  normalizing the parent on slot writes fixed that case.
- Focused API/unit run with the runner workaround described below: **101 passed**, one upstream
  Starlette/AnyIO deprecation warning, in 40.39s (before adding three final code-fixture cases).
- Final full-suite command: `cd backend && PYTHONPATH=/tmp ../.venv/bin/python -m pytest
  -p pytest_avatar_poll` — **466 passed, 6 failed, 1 warning**, exit 1, in 128.98s.
  All **104 tests** in the four task-owned test files passed (including the three final
  fixture cases). The manifest test used the exported client manifest and did not skip.
  Complete runner output: `/tmp/avatar-v3-full-final.log`.
- The six failures are stale v2 expectations in files outside the approved edit scope;
  there were no other failures:
  - `tests/test_avatar_v1.py::test_catalog_and_unconfigured_defaults` expects model_id v2.
  - `tests/test_avatar_v1.py::test_legacy_row_and_put_convert_without_migration[original-tee-white]`
    expects model_id v2.
  - `tests/test_avatar_v1.py::test_legacy_row_and_put_convert_without_migration[forest-nthu_hoodie-purple]`
    expects model_id v2.
  - `tests/test_avatar_v1.py::test_legacy_row_and_put_convert_without_migration[amber-tee-amber]`
    expects model_id v2.
  - `tests/test_party_lobby.py::test_lobby_requires_current_membership_and_seats_follow_join_order`
    expects each appearance model_id to be v2 (height redaction assertions passed before it).
  - `tests/test_table_profile.py::test_wardrobe_owner_revision_and_private_read` expects the
    removed `nthu_hoodie` outer item after a legacy robot palette write.
  These were not edited, skipped or hidden. Coordinate their expectation updates separately.
- Ruff on the three edited backend modules and four edited test files: **passed**.
- Scope check: `.venv/bin/python scripts/check_scope.py --owner social --base origin/main`:
  **failed** because it inventories the entire pre-existing mixed workspace, including other owners'
  and shared changes. Policy, base and other owners' files were not modified to suppress that result.
- TypeScript typecheck/lint, client build, manual UI/device checks: **not run**; client/assets are
  owned by Claude Code in parallel and outside this task.

### Test runner limitation

The requested normal command, `cd backend && ../.venv/bin/python -m pytest`, was attempted with a
45-second external timeout. It collected the suite but stalled in the first Starlette TestClient
startup; the process required termination (exit 137). Runtime emitted `Failed to create stream fd:
Operation not permitted`. A targeted faulthandler run showed the main thread waiting for AnyIO's
portal and the event-loop thread blocked in epoll. This affects tests before application requests.

To exercise real API tests without modifying project code or dependencies, a temporary pytest
plugin at `/tmp/pytest_avatar_poll.py` caps `selectors.EpollSelector.select()` waits to 1ms so the
loop processes queued thread callbacks despite lost wakeups. It does not alter app requests,
responses, assertions, authentication or validation. The final command is:

```bash
cd backend
PYTHONPATH=/tmp ../.venv/bin/python -m pytest -p pytest_avatar_poll
```

Reproduce the temporary plugin if needed (outside the repository):

```python
import selectors
_original_select = selectors.EpollSelector.select

def _poll(self, timeout=None):
    return _original_select(self, min(timeout, 0.001) if timeout is not None else 0.001)

selectors.EpollSelector.select = _poll
```

A normal full-suite run in the team's unrestricted local environment is still needed.

## Contract ambiguities and proposed clarifications

No edits were made to the approved feature contract. Proposed documentation clarifications:

1. **Repeated colour IDs:** explicitly define per-item hexadecimal values for unqualified pink,
   grey and cream. Current catalog uses the shirt's light pink `#F4D6DF` for stripe knit/cardigan,
   v2 pink `#E8A6B9` elsewhere, the pleated skirt's explicit grey `#6E6B78` only for that skirt,
   v2 grey `#9CA3AF` elsewhere, cream `#F6EFD8` except the leg-warmers' explicit `#F7F4EE`.
   This retains explicit item overrides and existing basic swatches. Owner review should confirm
   this palette interpretation before freezing the new codes for release.
2. **Saved-slot code during migration:** state that GET regenerates the code to match the converted
   outfit, preserving slot/name/updated_at, and the next write persists that representation.
3. **Legacy input compatibility:** the v3 contract specifies old stored values but does not state
   whether to retain robot/v1 PUT input support. It remains accepted with strict legacy validation
   and converts to v3 defaults; pose resets to Idle. Document or explicitly retire those inputs.
4. **Code version terminology:** specify code version 7 (versions 2–6 already shipped for v2
   avatars), with all previous versions rejected. Catalog/appearance version remains 3.

## Integration notes and human follow-up

- Claude's renderer should consume catalog meshes/tints, eyes `{color}`, full body defaults and
  new clothing slots. Any face/hair is valid on either body; `set` is a picker grouping only.
- Manifest test reads `apps/client/assets/avatar/bite-avatar-v3.json`, then falls back to
  `.cache/avatar-v3/bite-avatar-v3.json`; it skips with an explicit reason only if both are absent.
- Update the six stale test expectations listed above in a coordinated follow-up; their files
  are outside this task's allowed paths. The full suite currently remains red.
- Generated `docs/openapi.json` is outside this task's allowed files. The integrator should regenerate
  it alongside Claude's coordinated client changes before integration.
- Leader and affected-owner review is required before merging. No current completion percentage
  or client/device readiness is claimed.

## Security/privacy notes

All choices are validated server-side against local catalog IDs, item slots and item-specific
colours. Unknown nested fields and private/application fields in outfits are rejected. Heights
remain owner-only, public/lobby appearances redact height_cm, saved outfits remain owner-only,
and codes carry neither height nor identity. Existing canonical profile/block/restriction checks
and atomic SQLite revision checks remain. No service, cloud dependency, secret or media change.

## Proposed PR description

**Title:** Serve avatar v3 catalog and migrate stored looks with versioned outfit codes

The new boy/girl renderer requires a different catalog, face/eye shape and seven clothing slots.
This change serves the approved v3 catalog, validates shirt-only ties and dress exclusions, and
converts stored v1/v2 avatars and saved outfits to body defaults while retaining body choices and
private height. New height-free v7 outfit codes reject older layouts. Storage stays in the existing
JSON column; reads do not write, and subsequent saves persist v3.

**Validation:** See actual results above, including the sandbox runner limitation and any remaining
out-of-scope stale v2 test assertions. Client/device validation belongs to the coordinated renderer
work and is not claimed by this backend change.
