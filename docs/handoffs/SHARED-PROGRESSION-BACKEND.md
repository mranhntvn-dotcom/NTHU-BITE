# SHARED-PROGRESSION-BACKEND Handoff — server rewards and collection locks

**Owner:** Shared backend; direct leader-approved assignment  
**AI agent used:** Codex  
**Branch / PR / Issue:** `agent/progression-backend`; direct task, no Issue or PR created  
**Date:** 2026-11-12  
**Status:** Ready for Review

**Owner scope / base commit:** Task changes start at `e3360603`; worktree was clean.
No staging, commit, branch switch, push, merge, real DB upgrade or client edits.
**Shared approval:** Direct task and [approved spec](../features/SHARED-PROGRESSION.md),
with the top 2026-11-12 entry in `DECISIONS.md`. Frozen section 6 is unchanged.

## Summary

Implements all `/api/v1/progress` routes, XP/coins, deterministic daily/weekly quests,
stamps/gold, achievements, distinct-day pair milestones, month-bound seasonal rewards,
visibility and three leaderboard scopes. Serialized append-only ledger grants are
idempotent, with zero-XP source rows retaining caps and evidence after deletion.
Quest claims and purchases cannot double-grant or double-spend under retries.

Source writes reconcile rewards in their existing transaction. Reads backfill old
server records and settle completed quests at reset without a worker. Receipt-day
caps and all period boundaries use Taipei; past reset rewards belong to their period.
Epic/Legendary predicates use gold or verified pair days, never self-reported totals.
`/club/stats` CP aliases XP and uses the new level curve; private analytics remain.

## Changed files

- `backend/app/modules/progression/{rules,models,schemas,service,router,interface}.py`
  and `__init__.py`: economy, persistence, frozen routes and integration surface.
- `progression/evidence.py`: source adapters, immutable photo allocation/versioning;
  `quests.py`: stable assignment/claim/reset; `public.py`: strict sharing projections.
- `backend/migrations/versions/v0018_progression.py`, `migrations/env.py`, `app/main.py`:
  additive tables, metadata registration, mounted routes and schema head.
- `backend/app/modules/club/avatar_catalog.py`: rarity and appended colorways;
  existing colors/items remain Common, all existing indices preserved.
- `club/wardrobe.py`, `club/outfits.py`: locked-key rejection on every persisted save,
  plus `/club/character` PUT alias with existing appearance/revision semantics.
- `club/service.py`, `club/router.py`: XP/level/badge compatibility, read locks/commit,
  and a two-line meal-create reconciliation hook.
- `social/router.py`: two-line post-create hook, inside the existing transaction.
- `together/meals.py`: four-line completed-attendance hook for confirmed people.
- `together/router.py`: three-line capture/completion hook for both participants.
- `notifications/interface.py`, `notifications/router.py`: owner reward notifications
  and owner-only feed visibility, reusing existing summaries/read controls.
- `food/import_catalog.py`, `scripts/{migrate_local,database_check,create_test_account}.py`:
  necessary recognition of approved schema 0018; no import/provision policy changes.
- `backend/tests/test_progression.py`: service/API, caps, retries, gold, locks, seasons,
  quests/reset, privacy, notifications, boards, rate limits and concurrent purchase tests.
- Existing `test_avatar_v3`, `test_club`, `test_club_integration`, `test_migrations`,
  `test_club_migration` and `scripts/test_test_account.py`: replace obsolete CP/catalog/
  current-head expectations; preserve historical explicit-0017 migration coverage.
- `docs/API.md`, `docs/SCHEMA.md`, this handoff and `INDEX.md`.

Antigravity's `backend/tests/test_progression_contract.py` was never created or edited.

## API / schema / shared-contract impact

Migration 0018 adds `progression_ledger`, `progression_unlocks`, `progression_quests`
and `progression_visibility`. Existing `club_preferences.leaderboard_opt_in` remains
the sole opt-in flag, preserving existing consent. All old rows remain intact.
Upgrade explicitly on a private backed-up DB; startup refuses an old head. The
migration intentionally refuses downgrade. No new dependencies or external services.

Keys are `item:color`; API schemas normalize rarity/frame values to lowercase. Common ownership is
derived, not copied into rows. Hidden public fields are omitted, hidden board frames
are null. Public stamps omit dates/dish history; partner names require both consents.
Private account gates, restrictions and either-direction blocks still apply.

## Actual tests and results

- Original implementation full backend pytest with temporary sandbox polling plugin: **541 passed**,
  **1 warning**, exit 0, in **155.86 seconds**. Log: `.cache/progression/full-final.log`.
- Original focused progression tests: **22 passed**, one upstream Starlette deprecation warning.
- Earlier affected-file regression run: **79 passed**, one warning.
- Backend Ruff and changed-script Ruff: **passed** (`.cache/progression/ruff-final.log`,
  `ruff-scripts.log`). Diff whitespace passes with `core.whitespace=cr-at-eol` for
  existing CRLF source files; original newline conventions are preserved.
- Normal pytest attempted with a 25-second external timeout: stalled before the
  first application request (exit 124). Faulthandler shows AnyIO portal waiting / epoll sleeping,
  matching the prior avatar handoff. Temporary `/tmp/pytest_progression_poll.py`
  limits epoll waits to 1ms; app requests/assertions/auth remain unchanged.
  Effective test command: `cd backend && PYTHONPATH=/tmp .venv/bin/python -m pytest
  -p pytest_progression_poll -q`. No maintained runner/config workaround was added.
- Scope checker: **failed**, as expected for a shared cross-owner assignment against
  distant `origin/main`; includes inherited paths. Full log `.cache/progression/scope.log`.
  No owner policy, exemptions or misleading alternate base was used.
- Manual UI, client checks, native/device checks and unrestricted pytest: **not run**.
  Standalone test-account HTTP provisioning checks were not run (no network).

## Known problems / incomplete criteria

- Current v3 has no graduation gown/cap meshes. Golden uses existing blazer, tie and
  hoodie meshes; no missing asset was invented. These are examples in spec section 3.
- November/December 2026 seasonal swatches are configured. Further months need
  append-only definitions/swatches; keep each item's v7 color index below 16.
- Historical actions hard-deleted before this feature first observed them cannot
  be recovered. Hooks preserve all subsequent granted actions without reversal.
- The full front-end flow/contrast and `make test` acceptance belong to integration.
  Leader should regenerate `docs/openapi.json` with the integrated API/client work.

## Integration notes and next agent instructions

Affected Social, Together and Food owners review the minimal hooks/helper edits.
Antigravity integrates independent contract tests without this agent editing them.
An independent read-only review reproduced photo reassignment; regression tests
failed first, then passed after reserving both meal and photo evidence. Replacement
Together captures use `(photo ID, server creation time)` within the source namespace.
No remaining important reviewer finding is outstanding.

## Security/privacy notes

Only internal functions can grant rewards. Client IDs, prices, GPS and consumption
dates cannot grant verified status. Modern meals need two accepted confirmations;
legacy dorm/manual status alone is not GPS proof. Captured same-day photos qualify
separately. Reward evidence stores IDs/names/provenance, not coordinates, captions,
media keys, spending or nutrition. No credentials/media/database files were published.

## Rarity contract correction — leader follow-up, 2026-11-12

Base `41e2c94`; direct leader clarification requires lowercase progression API enums.
`schemas.Rarity` now normalizes internal names before validating lowercase literals.
The public route uses a typed response for frame and nested collection items, with
unset fields excluded to preserve visibility. Internal catalog/economy are unchanged.
Six parameterized API cases failed first on title-case output, then passed; the
focused suite is **28 passed**, one warning. Full follow-up run: **547 passed**,
**1 warning**, exit 0, in **163.45 seconds**, using the same sandbox polling plugin.
Backend Ruff and live OpenAPI enum inspection passed. Logs: `.cache/progression-rarity/`.
Scope still requires shared-owner coordination against `origin/main`; no policy changes.
No commit, client edits, schema migration or independent contract-test edits.

## Proposed PR description

Implement server-owned BITE progression and collection locking under the frozen v1
contract. Add one forward-only migration, transactional idempotent rewards and
visibility-filtered leaderboards/public summaries; preserve Club XP compatibility.
Validation: full results above. Requires affected-owner review and UI integration;
no merge or Issue status change is requested by this handoff.
