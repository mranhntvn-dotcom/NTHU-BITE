# TEAM-PUBLISH-001 — Share development snapshot and clone instructions

**Owner:** Project leader / shared integration.
**AI:** Codex.
**Date:** 2026-10-14.
**Assignment:** Direct request to push to GitHub and explain teammate onboarding.
**Branch:** team/development-baseline, created from c9ceeb9.
**Target remote:** origin, https://github.com/mranhntvn-dotcom/NTHU-BITE.git.
**Status:** Ready for review/publication; final push outcome is verified against
remote Git refs and reported in the delivery message, not inferred from this file.

## Snapshot scope

The user's publish request covers the current implementation and teamwork
materials. Existing main is still 2ff1ee4, so teammates must clone the explicit
development-baseline branch until human review/merge. No automatic main merge.
Existing Food/Auth/planner modifications, schema 0006, tests, specs and prior
handoffs are preserved in this snapshot, alongside TEAMWORK-SETUP docs/tooling
and 3,769 cache removals already staged by that task. It is not a claim that all
pending product policy, integration or device acceptance is complete.

## New changes for publication

- docs/GETTING_STARTED.md: exact clone URL/branch, task branches, dependency
  setup, local env/DB/account isolation, explicit DEMO import, scope base and PR flow.
- README.md, TEAM_WORKFLOW.md, docs/README.md, docs/RUNNING.md: link onboarding
  and distinguish temporary shared branch from the normal post-integration main flow.
- DECISIONS.md and docs/APPROVALS.md: record explicit push authorization.
- backend/app/modules/food/import_catalog.py: allow existing schema 0006. Fresh
  startup initially failed because allowlist ended at 0005, despite source head 0006.
  No other importer validation, insert-only behavior, API or DDL changed.
- backend/tests/test_migrations.py: actual empty DB upgrade → DEMO import →
  duplicate import rejection without changed row counts; FK integrity preserved.
- apps/client/tests/api.test.mjs: remove only an existing extra EOF blank line
  so the publication diff passes whitespace checks; no test behavior changed.
- docs/PR_TEAM_PUBLISH_001.md and this handoff: prepared review materials.

## Actual checks

- Backend pytest before fix: 140 passed, one Starlette deprecation warning;
  process exit 0 with a Windows temp-cleanup PermissionError printed at exit.
- Fresh HTTP startup before fix: FAILED, importer rejected revision 0006.
- Backend pytest after fix with dedicated ignored --basetemp:
  **141 passed**, one Starlette deprecation warning, exit 0, no cleanup traceback.
- scripts/startup_smoke.py after fix: **PASS**, real FastAPI HTTP, fresh Alembic
  migration, catalog import, auth/test account create+reuse, planner, profile and
  token revocation. Uses disposable synthetic DB; no saved DB migration.
- Client npm test: **42 passed**; typecheck/lint **passed**.
- Normal web export --clear: **passed**, 811 modules; dist stays ignored.
- Ruff backend app/migrations/tests + scope scripts: **passed**.
- Script unittest discovery: **30 passed, 1 skipped** because dependencies are
  installed (missing-dependency branch not exercised). Fixture-failure messages
  inside checkpoint tests are expected.
- Whitespace, staged file inventory, high-confidence credential-pattern checks
  and remote-ref verification are performed before/after publication; actual
  results are reported in the delivery message. No broad security audit implied.

Not run: rendered browser E2E, physical native devices, actual LAN, fresh-machine
dependency installation, GitHub CI/settings/collaborator changes. Fresh DB DEMO
import does not guarantee nutrition values: 0006 seeds only pre-existing dish IDs;
newly imported dishes can legitimately have missing nutrition.

## Team follow-up

Leader invites actual GitHub accounts if needed. A/B/C clone the same shared
branch, make separate task branches, own local credentials/DB/media and use the
bounded AI template. Before main integration: reconcile contract/doc mismatches,
review unresolved product decisions, run cross-module/device acceptance and peer
review the whole snapshot. No CODEOWNERS usernames or collaborator identities
were invented. No force push/history rewrite or Issue-Done action.
