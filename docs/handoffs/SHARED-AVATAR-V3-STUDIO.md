# SHARED-AVATAR-V3-STUDIO — v3 Studio, icon renderer and cleanup

**Owner:** Shared avatar / client; leader/owner-approved direct assignment, 2026-11-10  
**AI agent:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no Issue number; no PR opened  
**Date:** 2026-11-10  
**Status:** In Progress — Studio implemented; PNG icon generation blocked by sandbox

**Owner scope / base commit:** Exact paths in the direct assignment; HEAD
`46b1f797614ab04d966f4d207de28013ec5ea970`. Existing mixed workspace preserved.
No staging, branch switch, commit, push or merge. Before-edit copies of the existing
Studio/helpers and three backend tests are in `/tmp/avatar-v3-studio/` for local review.
**Shared changes and approval:** This direct assignment authorizes the named client,
script/cleanup and backend-test paths. The binding contract is
[SHARED-AVATAR-V3](../features/SHARED-AVATAR-V3.md). No contract edits.

## Plan and approach

Retain the approved [Studio UX](SHARED-AVATAR-STUDIO-UX.md) and replace its stale
catalog assumptions. Test clothing transitions and body defaults first, update the
panels, add local GLB icon rendering, remove only unused v2 tooling, update stale
backend expectations, then run the requested checks. Use existing dependencies.
Python remains authoritative; local UI rules only keep the draft compatible.

## Implemented behavior

- Categories are Body, Face & hair, catalog slots in their published order,
  Accessories and Outfits. Skin tones moved to Face & hair; eye-style controls
  were removed. Faces and hair are grouped by their catalog `set`, current body's
  group first, with Boy styles / Girl styles headings. Both bodies can use either set.
- Boy/Girl switches the figure's body type. An untouched current catalog default
  switches to the target body's full default; customized skin, hair, clothing or
  sliders remain unchanged. Height, preview pose and revision survive switching.
- Optional slots have None cards. The contract also requires both top and bottom
  when no dress is worn: their None controls are disabled in that state, with an
  explanatory sentence. Removing a dress restores a catalog-derived top/bottom
  pair; shoes cannot be removed. No arbitrary garment IDs are supplied by Studio.
- Dresses clear top, bottom and neck. Selecting a top or bottom clears the dress
  and supplies the missing separate. A tie selects the first required top listed
  in its catalog prerequisite; replacing that top clears an incompatible tie.
  Unknown items, invalid colors and unavailable prerequisites leave the look intact.
- Random looks preserve body type, height, sliders, pose and revision, choose only
  catalog options and satisfy dress/tie/shoes rules. Empty/partial catalogs remain safe.
- Accessories shows exactly “Accessories are coming soon.” for the empty v3 list.
- Fixed preview, tabs and actions; scrollable options; save/undo/discard/revision
  behavior remain intact. Existing English labels, focus/selection affordances and
  48px controls remain; swatches now have 8px gaps. Image cards display rendered
  thumbnails as pictures rather than tinting the whole image as a silhouette.
- The flat PaperDoll fallback recognizes the v3 dress/skirt meshes and textured
  top material colors rather than the removed v2 mesh names.

## Changed and added files

- `apps/client/src/avatar/AvatarStudio.tsx` — v3 panels and optional None controls.
- `apps/client/src/avatar/studio/catalog.ts` — selection, grouping, body switching,
  clothing/removal rules and randomization.
- `apps/client/src/avatar/studio/StudioOptions.tsx` — thumbnail rendering and swatch spacing.
- `apps/client/src/avatar/PaperDoll.tsx` — v3 garment fallback compatibility.
- `apps/client/src/avatar/icons.generated.ts` — removed stale imports of already
  deleted v2 PNGs. Currently an explicitly empty registry, so cards use their
  existing label fallback until the renderer succeeds. **This is incomplete.**
- `apps/client/tests/avatar-studio-catalog.test.mjs` — v3 fixtures and behavior tests,
  including 1,000 random looks against the actual Python catalog.
- `apps/client/tests/avatar-studio-icons.test.mjs` — all-catalog icon coverage,
  PNG signature/dimensions and 40 KiB budget. **Currently fails because icons are absent.**
- `scripts/avatar/render_icons.mjs` — catalog-driven 256px PNG generation and static
  Metro imports. Reads the actual Python catalog and GLB bounds, uses head/garment
  framing, neutral garment colors, local Three.js and the existing preview page via
  Playwright request interception. All requests are fulfilled locally; no HTTP server,
  API authentication, external service or internet request is required. Pillow optimizes
  output losslessly. Publishing output waits until all renders have completed.
  `--plan` validates and lists the 39 icon jobs without launching Chromium.
- `.gitattributes` — generator comment updated; `linguist-generated` marking retained.
- `backend/tests/test_avatar_v1.py` — expected v3 catalog, migrated defaults, slots,
  model IDs and migrated Idle pose. Strict legacy request/negative tests retained.
- `backend/tests/test_party_lobby.py` — expected v3 appearance model ID.
- `backend/tests/test_table_profile.py` — legacy palette conversion now expects the
  default white tee in `top`, replacing the retired NTHU hoodie expectation in `outer`.
- This handoff.

`studio/session.ts`, `StudioSheet.tsx` and the session tests were read and retained.
No edits to `backend/app/**`, `character.ts`, `resolveLook.ts`, `AvatarFigure.tsx`,
the feature contract, GLBs, manifest, dependencies, navigation or design tokens.

## Removed files and dependency evidence

Removed the four files in `scripts/avatar_review/`: `gltf.py`, `render.py`, `sheet.py`
and `wardrobe_sheet.py`, plus their local Python bytecode cache. Also removed
`scripts/test_avatar_asset.py` and `scripts/test_avatar_review.py`.

Before removal, `rg` found that this review renderer was consumed only by those
retired avatar tests and its own sheet scripts. They reference removed v2 assets,
eye styles/accessories, defaults or `scripts/avatar/generate_avatar.py` (already deleted).
The current `scripts/avatar/` generator and pose checks do not import them.
Dated specs/handoffs still mention these commands; those historical files are outside scope.

**Retained `scripts/check_character_asset.py` unchanged** because
`scripts/test_source_metrics.py` still imports `inspect_glb` and `verify` from it.
That legacy checker/test pair still references retired assets/validation paths;
retiring or updating the remaining consumer needs separate scope. The current v3
manifest/catalog validation is covered by the backend v3 tests.

## API / schema / security impact

No API, schema, authentication, migration or privacy change. Exact height stays
owner-only and outside saved outfits. No private DB/media or credentials used for
icons or copied to source. No backend implementation or protected client file edits
were needed. No requested changes to the three protected client files or contract.

## Actual commands and results

Logs are under `/tmp/avatar-v3-studio/` (local temporary evidence, not committed).

- Test-first catalog run: 4 passed / 8 failed, exposing removed eye styles,
  dress/neck handling, tie prerequisites and missing v3 selection helpers.
  Updated implementation then passed these behavior tests.
- `cd apps/client && npx tsc --noEmit -p .`: **passed, zero errors**, including
  the final Studio/PaperDoll/empty icon-registry state. `typecheck.log`.
- The exact requested chain `npx tsc --noEmit -p . && npx eslint . && npm test`
  stopped at ESLint. `npm test` was subsequently run separately.
- `cd apps/client && npx eslint .`: **failed: 6,328 errors / 6,480 warnings**.
  A JSON-format rerun records the same totals in `eslint-all.json`.
  Errors: 6,314 in existing generated `artifacts/web` bundles; 1 in
  `e2e/in-process-transport.mjs`; 7 in `e2e/social-v2.mjs`; 2 in `metro.config.cjs`;
  4 undefined-Buffer errors in `tests/image-policy.test.mjs`. These paths were not edited.
- `cd apps/client && npx eslint app src`: **passed, 0 errors / 24 warnings**.
  Existing React hook/render warnings remain outside the edited files. `eslint-source.log`.
- `cd apps/client && npx eslint src/avatar/AvatarStudio.tsx src/avatar/PaperDoll.tsx
  src/avatar/studio tests/avatar-studio-*.test.mjs`: **passed, no diagnostics**.
  `eslint-owned.log`.
- `cd apps/client && npm test`: **failed**, Node's isolated runner reports
  18 passing / 2 failing test files (`api.test.mjs`, `avatar-studio-icons.test.mjs`).
  `npm-test.log`. Sandbox also emits `Failed to create stream fd: Operation not permitted`.
- `cd apps/client && node --test --test-isolation=none tests/*.test.mjs`:
  **97 passed / 2 failed**, no skips. `client-no-isolation.log`.
  Failures are `real localhost HTTP round trip sends login JSON and authenticated filters`
  (`listen EPERM: operation not permitted 127.0.0.1`) and
  `every published v3 icon has a registered 256px PNG within 40 KB` (39 missing icons).
- `cd apps/client && node --test --test-isolation=none
  tests/avatar-studio-catalog.test.mjs tests/avatar-studio-session.test.mjs`:
  **23 passed**, no failures/skips. `studio-green.log`.
- `node --check scripts/avatar/render_icons.mjs`: **passed**.
- `node scripts/avatar/render_icons.mjs --plan`: **passed**, 39 unique icon IDs,
  valid catalog meshes and computed framing. `icon-plan.json`.
- `node scripts/avatar/render_icons.mjs`: **failed at Chromium launch**.
  Chromium exits with `FATAL:content/browser/sandbox_host_linux.cc:41`,
  `shutdown: Operation not permitted (1)` / SIGTRAP. No PNGs were generated.
  `icons.log`. An alternate single-process launch also failed. No sandbox escalation used.
- `cd backend && ../.venv/bin/python -m pytest`: collected 472 tests, then
  **stalled at the first TestClient startup**, stopped by a 45-second external timeout
  (exit 124). `backend-requested.log`.
- Supplemental backend run using the existing temporary workaround documented in
  [SHARED-AVATAR-V3-BACKEND](SHARED-AVATAR-V3-BACKEND.md):
  `cd backend && PYTHONPATH=/tmp ../.venv/bin/python -m pytest -p pytest_avatar_poll`:
  **472 passed, 1 upstream Starlette/AnyIO deprecation warning, 131.40s**, exit 0.
  `backend-poll.log`. The temporary plugin caps epoll waits to 1ms to process thread
  callbacks; no request, assertion or project source is modified. No backend bug found.
- `.venv/bin/python -m ruff check backend/tests/test_avatar_v1.py
  backend/tests/test_party_lobby.py backend/tests/test_table_profile.py`: **passed**.
- `.venv/bin/python scripts/check_scope.py --owner social --base origin/main`:
  **failed**, because it reports the whole pre-existing mixed workspace's shared and
  other-owner changes. `scope.log`. No policy/base/exemptions were changed to suppress it.
- Browser/manual Studio layout, thumbnail appearance, native device and screen-reader
  checks: **not run**, Chromium startup blocked; native hardware unavailable.
  Whole-repository `scripts/test_source_metrics.py` was not run (retained consumer outside task).

## Remaining work / integration instructions

1. In an unrestricted local browser environment run from repository root:
   `node scripts/avatar/render_icons.mjs`. This must produce the 39 face/hair/item
   PNGs in `apps/client/assets/avatar/icons/` and replace the empty icon registry.
   Inspect framing, texture visibility and neutral colors; the actual render path
   is authored but **has not completed here**. Script requires the existing root
   `.venv` with Pillow/Pydantic and client Playwright/Three.js dependencies.
2. Rerun `cd apps/client && npm test` and the requested normal backend suite.
   The icon regression intentionally remains red until all assets are present.
3. Inspect Studio on narrow/wide layouts and native devices: body switching,
   group order, swatches, None behavior, scrolling/fixed actions, save/reopen,
   discard and saved outfits. The fixed layout/session code was preserved, but
   this run supplies no manual UI acceptance evidence.
4. Resolve existing full-directory ESLint failures in a separately scoped cleanup.
   The conditional top/bottom None behavior follows the binding validation rules;
   allowing bare separates would require a coordinated contract/backend change.

## Prepared PR description (draft; blocked on icon generation)

**Title:** Adapt Avatar Studio to the v3 catalog and retire v2 review tooling

Avatar Studio now uses v3 body defaults, grouped faces/hair, seven clothing slots,
conditional None controls and catalog-driven dress/tie rules. It preserves draft,
revision, save/undo/discard and owner-height behavior. Adds a local preview-based
icon renderer, updates three legacy backend test expectations and removes unused
v2 tooling while retaining the still-imported asset checker.

Validation: TypeScript passes; task files lint clean; 23 Studio behavior tests pass;
backend polling-workaround suite passes all 472 tests. **Not ready for integration:**
39 PNG icons still require generation outside the Chromium-blocked sandbox. Full
client run is 97/99 (missing icons and localhost EPERM); full-directory ESLint has
existing generated/e2e/config/test errors. Normal backend TestClient startup and
manual/native UI acceptance require an unrestricted rerun.
