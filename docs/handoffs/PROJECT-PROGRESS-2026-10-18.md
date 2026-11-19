# PROJECT-PROGRESS-2026-10-18 handoff

**Owner:** Shared; direct leader request for project progress and unfinished items  
**AI agent:** Codex  
**Branch / Issue:** feature/accounts-together-reform; no Issue supplied  
**Date:** 2026-10-18  
**Status:** Ready for report review; product acceptance remains incomplete  
**Owner scope / base commit:** Documentation only; inspected HEAD `46b1f79`  
**Shared changes:** Two existing report documents, authorized by the reporting request

## Summary

Refresh the earlier same-day report against the substantially expanded workspace.
Schema startup now agrees on 0011; matching/chat/groups and the latest account/
Together refinement have code and API tests. Record actual checks, sparse DEMO
catalog, missing nutrition, Planner consistency risks, stale contracts, remaining
browser/native acceptance, integration and milestone work without assigning an
unsupported completion percentage.

## Changed files

- [Project report](../archive/reports/PROJECT_PROGRESS_2026-10-18.md).
- This handoff, including the prepared PR description.

## API / schema / shared-contract impact

None. Runtime, configuration, data and binding specifications were not edited.
The report notes existing 0011 code vs 0010 API/schema documentation and 12 missing
OpenAPI paths. The feature owner must complete those coordinated updates.
No branch switch, migration, server restart, reset, commit, push or merge occurred.

## Actual checks and results

- In `apps/client`: `npm.cmd test` (48 passed); `npm.cmd run typecheck` and
  `npm.cmd run lint` passed.
- In `backend`: `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider
  --basetemp <unique-root-.local-path>`, with `DATABASE_URL=sqlite:///:memory:`
  and bytecode disabled: **189 passed, 1 failed**, one upstream deprecation warning.
  `test_five_mb_boundary_and_high_resolution_are_preserved` encountered a
  PermissionError creating a synthetic avatar in the default media directory.
- That one test reran with escalation, a unique disposable DB/temp root and
  `MEDIA_DIRECTORY` under a separate unique `.local` path: **1 passed**, same
  upstream warning. Do not describe this as a clean full-suite rerun.
- Initial full-suite invocation did not run tests because the PowerShell path
  expression evaluated to null. Corrected to an explicit workspace temp root.
  The first escalated retry stopped at setup because a nested temp parent did
  not exist; corrected to a unique root directly under existing `.local`.
  These invocation errors were not product-test failures.
- `.venv/Scripts/python.exe -B -m ruff check --no-cache app tests migrations`:
  **failed**, I001 in `app/main.py` and `migrations/env.py`, E501 in
  `app/modules/together/experiences.py:63`. No source fix attempted.
- Read-only SQLite aggregate inspection: revision 0011; integrity ok; zero FK
  violations; canteens 3 non-DEMO + 2 DEMO, shops 2 non-DEMO + 2 DEMO,
  dishes 6 all DEMO, nutrition 0. No private account/media rows read.
- GET local API health and Expo status: ok/0011/test and packager running.
  Existing processes were queried, not started or restarted.
- Generated OpenAPI in memory only and compared to stored JSON: 95 current paths,
  83 stored paths, 12 missing paths, no removed paths. No export was written.
- `check_scope.py --owner social --base origin/main`: **failed**, 4072 changed
  paths across existing cross-owner changes and old-main divergence. Log:
  `.local/progress-20261018-scope.txt`. No exemption, base or policy change used.
- Browser journeys, physical devices, native builds, web export, script suite,
  LAN/on-site GPS/camera, fresh install and saved-DB upgrade: not run here.
- Both report documents passed UTF-8/newline/whitespace checks and all six
  relative links resolved. `git diff --check` passed; existing source line-ending
  warnings remain. Both report files were already untracked at task start.

## Known problems and follow-up

Prioritize sourced Food/nutrition, Planner date/slot/total correctness and product
retention/provenance decisions; then latest refinement browser QA, Python lint,
contract export and per-task evidence. Complete two-device/third-account-denial
rehearsal and human cross-owner review at an identified commit. Current app
availability and earlier browser checks do not certify the newest refinement.

Earlier scope/roadmap descriptions of independent Friend records, manual
fallback and unstarted Passport work are superseded where current dated approvals
apply; reconcile them during integration rather than copying stale requirements.
Owner/reviewer names, reviewed acceptance scores and TA Python metric remain
unverified. No missing feature or OPEN choice was implemented by this task.

## Security/privacy

Only technical evidence and catalog aggregates are reported. No credentials,
tokens, original images, user identifiers or precise locations are included.
Tests use disposable account databases; the isolated media retry uses a separate
temporary store. Saved application DB was opened read-only for this report.
Local test artifacts and scope logs remain ignored.

## Prepared PR description

Title: Refresh 18 October project progress and remaining acceptance work

Update the project report for the current schema-0011 workspace, distinguishing
implemented matching/chat/groups and account/Together refinement from outstanding
browser/native acceptance. Record DEMO-only dishes, absent nutrition, Planner
consistency risks, three Python lint findings and twelve missing OpenAPI paths.
Documentation only; no runtime contracts or saved data change.

Validation: client 48 tests, typecheck and lint passed. Backend full run: 189
passed, one media-write permission failure; the failed test passed separately
with escalation and isolated media. Backend Ruff failed with three findings.
Read-only SQLite integrity/foreign keys, API/Expo availability and in-memory
OpenAPI comparison checked. Scope gate fails on existing cross-owner divergence;
no full browser/device or fresh-install acceptance was rerun.
