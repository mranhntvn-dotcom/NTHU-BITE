# SHARED-AVATAR-LOBBY-PY Handoff — generated avatar and member lobby

**Owner:** Coordinated Social + Together; lead Claude Code  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct assignment, no Issue; no commit/PR  
**Date:** 2026-11-08  
**Status:** Ready for Review (Python/server half)

**Owner scope / base commit:** Exact allowlist in [the task](../agent-prompts/CODEX-AVATAR-LOBBY-PY.md); starting HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`, with approximately 430 pre-existing mixed changes. Original versions of edited implementation/API files were copied to `/tmp/bite-avatar-lobby-py-baseline/` for comparison.
**Shared changes and approval links:** [Approved binding contract](../features/SHARED-AVATAR-LOBBY.md). Client source/routes/e2e are concurrently owned by Claude Code and were not edited. Only the two explicitly allowed generated client assets were written.

## Summary (human-readable)

Python now generates an original campus character with fitted wardrobe meshes,
a face, four hair styles, school lettering, 13 joints, six body morphs and
Standing/Idle/Wave clips. The GLB is self-contained and deterministic. The catalog
and Appearance v1 are served and validated by FastAPI; legacy rows/PUT bodies
convert without a migration. Saves retain the SQLite immediate write lock and
revision conflict behavior. Public appearances always remove exact height.

Table responses include member previews only for joined viewers. The member-only
lobby returns host-first seats, current attendees, self-declared check-in state,
public appearances and null empty seats. Left members disappear, and the existing
party visibility/block gate remains authoritative. Time options come from Taiwan
server time and exclude past slots for the requested date.

## Changed files

- `scripts/avatar/generate_avatar.py` — deterministic CLI and manifest; refuses overwrite without `--force`.
- `scripts/avatar/geometry.py` — indexed body surfaces, shell geometry, shared morph fields and computed smooth normals.
- `scripts/avatar/character.py` — body, face, hair, garments, accessories and skeleton bind positions.
- `scripts/avatar/gltf_writer.py` — embedded PNG lettering, binary accessors, skin, morph deltas/normals and animation clips.
- `scripts/check_character_asset.py` — retains the robot/provenance path; adds v1 accessor/geometry/skin/morph/clip/manifest validation.
- `scripts/test_avatar_asset.py` — nine determinism, overwrite protection, validation and corruption cases.
- `apps/client/assets/avatar/bite-avatar-v1.glb` and `.json` — generated asset and manifest.
- `backend/app/modules/club/avatar_catalog.py` — typed catalog, strict nested input/output models, allowlists, outfit rules, defaults and legacy conversion.
- `backend/app/modules/club/wardrobe.py` — v1 reads/saves/public helper, canonical profile gate and unchanged revision locking.
- `backend/app/modules/together/parties.py` — member previews, member-only lobby and dated time choices with response schemas.
- `backend/tests/test_avatar_v1.py`, `backend/tests/test_party_lobby.py` — 39 new API cases.
- `backend/tests/test_table_profile.py` — only three legacy response assertions updated to the new catalog/outfit shape; legacy PUT behavior remains exercised.
- `docs/API.md`, `docs/openapi.json` — focused API documentation and regenerated actual schemas.
- This handoff — implementation, verification and client follow-up.

## API / schema / shared-contract impact

- `/club/wardrobe` returns the full typed v1 catalog, including 18 basic/NTHU items.
- `/club/avatar` returns the owner's v1 appearance including exact height. PUT accepts strict v1 input without `model_id`, or the old palette/pose/revision body. Unknown/extra/nested fields and incompatible outfits return 422; stale revisions return 409.
- `/club/avatars/{identifier}` retains `can_view_profile` and always returns public height, including when the caller targets themself. The owner obtains exact height from `/club/avatar`.
- Party responses add `members_preview`; outsiders and former members get `[]`.
- `/together/parties/{identifier}/lobby` uses `require_party`, then checks active membership. Every seat appearance is public, including the caller's.
- `/together/parties/time-options` is declared before the UUID route. Optional `date` selects one of seven advertised Taiwan calendar days; the default is today. POST creation bounds are unchanged.
- No migration, new dependency, remote service, authentication or photo permission change. Existing `character_profiles.appearance` JSON holds the v1 value. Legacy reads do not write/increment revisions; the next save persists the new model ID.

## Actual tests and results

Requested `backend/.venv/bin/python` is absent. The existing installed runtime
`/tmp/bite-table-profile-acceptance-py/bin/python` was used, without installation.
The sandbox denies Unix-socket `send` with EPERM. This prevents unmodified
TestClient startup because asyncio's cross-thread wakeup socket cannot write;
a faulthandler trace and a standalone socketpair probe confirmed the cause.
A temporary pytest plugin `/tmp/bite_avatar_test_runtime.py` substitutes an
`os.pipe` for only asyncio's wakeup pair. It changes no repository files,
application checks, endpoints or test expectations. Outside this sandbox,
standard pytest does not need this adapter.

Commands below abbreviate that interpreter as `$AVATAR_PY`:

- `PYTHONPATH=/tmp:backend $AVATAR_PY -m pytest -p bite_avatar_test_runtime backend/tests -q` — **347 passed in 85.14s**, one upstream Starlette/AnyIO BlockingPortal deprecation warning. This final run includes self-targeted public-height redaction and the strict derived-height regression.
- `$AVATAR_PY -m pytest scripts/test_avatar_asset.py -q` — **9 passed**.
- `PYTHONPATH=scripts $AVATAR_PY -m pytest scripts/test_source_metrics.py scripts/test_avatar_asset.py -q` — **15 passed**, including legacy robot behavior/corruption coverage.
- `$AVATAR_PY -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py scripts/test_avatar_asset.py` — **passed**.
- Generator run into `/tmp/bite-avatar-determinism-a` and `-b`; `cmp` for both GLBs and both manifests, plus generated vs bundled GLB — **byte-identical**.
- `$AVATAR_PY scripts/check_character_asset.py apps/client/assets/avatar/bite-avatar-v1.glb` — **passed**; default old-robot invocation also **passed**.
- `$AVATAR_PY scripts/export_openapi.py` — **passed**. Path changes are limited to wardrobe/PUT-avatar and the two added party routes; referenced appearance/party schemas also change.
- `$AVATAR_PY scripts/check_scope.py --owner together --base origin/main` — **failed as expected for the pre-existing mixed/shared tree**. Full report: `/tmp/bite-avatar-lobby-scope.log`. No exemptions, altered ownership or misleading diff base were used.
- Red verification against isolated copies of the original implementation produced **6 expected failures** for missing v1/lobby/time choices. Additional regressions caught null derived-height input and owner-targeted public-height leakage before their fixes.
- Manual diagnostic: a Pillow projection of the actual neutral body/hoodie/pants/hair surfaces was inspected for silhouette. **Browser/WebGL/native rendering, client typecheck/lint/unit/e2e/export were not run**; those remain Claude Code's half.

Asset: **1,144,436 bytes**, **7,266 triangles**, **19 meshes**, **13 joints**.
SHA256: `868dfa0d1a6f7193b8f96193fb9171d5a8abb5fb0c1c4ae87700ddb3b712ecde`.
Every primitive has all six ordered position/normal morph targets and rigid
normalized skin weights. The texture is an embedded PNG; no external URI exists.

## Known problems / incomplete criteria

- Client integration and actual GPU/device appearance acceptance remain with Claude Code; diagnostic projection is not a browser rendering test.
- The normal unadapted backend pytest command cannot complete inside this sandbox because of the demonstrated socketpair restriction. The complete adapted suite runs the actual test assertions.
- Mixed-workspace scope checks require human separation/review before integration.
- No current course compliance or whole-product completion percentage is claimed. The final maintained-source snapshot is 18,104 / 29,720 nonblank lines = 60.92% Python, versus 40.14% of source bytes. These are different metrics; the grading definition still needs TA confirmation. Generated assets and dependencies are excluded. Report: `/tmp/bite-avatar-lobby-source-metrics-final.json`.

## Integration notes and next agent instructions

1. Load `bite-avatar-v1.glb`; recolor by material names and select meshes by catalog IDs. Apply the six morph influences as slider/100; base is slider 0, and mesh initial weights are 0.5. Apply uniform height scale relative to 1.70 m.
2. glTF has no portable mesh visibility property. Initial visibility is recorded as `node.extras.visible` and in the manifest; the client must hide every mesh except Body before applying selected hair/outfit/accessory/print visibility.
3. **Adapt the client time-options method and CreateTableSheet:** request `?date=<selected YYYY-MM-DD>` when the selected day changes. An undated call returns only today's remaining slots, which can be empty late at night. Tomorrow still returns the full slot list. Do not reuse today's filtered list for every future day.
4. Owner editing should fetch `/club/avatar`. Public profile/lobby values intentionally have null height_cm; they still have normalized height for display.
5. Appearance visibility inside the lobby does not grant private photo access; `avatar_path` may be null even while the 3D appearance is available.
6. Exact same-second join times tie by user_id, matching existing canonical membership order. No joined-at schema was changed.
7. No commit, branch switch, reset, stash, push, PR or package installation was performed. Original DB/media and robot assets were retained.

Suggested review description: Replace temporary character palettes with a locally
generated, catalog-controlled campus avatar while preserving legacy PUT saves and
revision conflicts. Add privacy-filtered member previews, member-only 3D lobby
state and Taiwan date/time choices. No migration or dependency additions. Validate
with the 347-test backend suite, nine generated-asset tests, determinism and Ruff;
client/device acceptance and selected-date slot requests remain coordinated work.

## Security/privacy notes

All actor IDs come from the existing session. Every nested appearance model
forbids extra fields; colors/items/styles come from server allowlists. Catalog
compatibility, exact-height normalization and revision writes are server-owned.
The public helper copies data before redaction; stored height is not mutated by
a lobby/profile read. Profile endpoints retain the canonical access check; lobby
access retains current membership and existing either-direction block/restriction
gates. No private media URI or precise location is added.

## Deviations and compatible interpretations

- Default height is **170 cm**, matching the asset's neutral height. Other body sliders are 50. The normalized default height is therefore **45** under the required formula.
- An additive optional `date` query resolves the flat time-options response's ambiguity: only the selected day's future slots are returned. Half-hour choices use the existing lunch/dinner classification windows. This needs the client adaptation above.
- Existing host-profile visibility remains in `require_party`, as explicitly requested. Eligible members can see a private attendee's 3D appearance; photo privacy remains unchanged. Private-host visibility was not silently relaxed.
- Equal second-resolution join timestamps use the existing user_id tie-breaker. If a former host is absent from a cancelled table, seat 0 stays empty rather than assigning the host marker to another member.
