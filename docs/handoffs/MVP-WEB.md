# MVP-WEB Handoff - Expanded rendered web workflows

**Owner:** Project lead (user)
**AI agent:** Codex
**Branch / PR / Issue:** Direct user assignment; feature/mvp-completion; no push or merge
**Date:** 2026-10-10T15:23:25.865094+00:00
**Status:** unverified (not merged; human review pending)

## Summary

Edge against real disposable FastAPI/SQLite: three accounts, auth/food/planner/posts/GPS/manual/streak/memories/profile, retry and 320/390/1280 widths.

Checks failed or could not run. Read checkpoint journal before retry.

## Source state

Core workflow run passed initially. Expanded run completed interactions but a browser NetworkError failed the uncaught-error assertion; later attempts were blocked loading JS by ERR_NETWORK_ACCESS_DENIED. One selector debug attempt had an encoding error, corrected.

## Changed files

apps/client/e2e/workflows.mjs, apps/client/e2e/export-test.mjs, scripts/web_smoke.py

## API / schema / shared-contract impact

See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.
Root planning documents are preserved. See saved MVP-COMPLETION approvals.

## Actual tests and results

- cwd=apps/client; node e2e/export-test.mjs: passed.
  See the JSON journal for exit code and captured output.
- cwd=.; backend/.venv/Scripts/python.exe scripts/web_smoke.py: failed.
  See the JSON journal for exit code and captured output.
- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.

## Known problems / incomplete criteria

Missing dependencies or failing checks keep this checkpoint unverified.
See docs/PROGRESS.md for current blockers and pending owner decisions.

## Integration notes and next agent instructions

Rerun this gate in a normal terminal with working local browser/socket access. Inspect screenshots. Device/release checks remain separate.
Verify again: python scripts/checkpoint.py finish MVP-WEB

## Security/privacy notes

Synthetic temporary fixtures; tests stop their own servers; credentials and GPS never logged.


## Precise browser evidence limit

Core pre-refinement run passed (see docs/checkpoints/mvp-web-core.json). Expanded
workflow assertions subsequently completed, but sandbox-denied Ionicons fonts
caused uncaught browser errors. Shared BiteIcon now handles a failed font promise
and renders fallback marks while labels remain usable. The latest full attempt
was then blocked on health/registration API requests with ERR_NETWORK_ACCESS_DENIED,
and had no uncaught page errors before that denial. The full gate is still
unverified; no failed assertion was removed or called successful.

An encoding error in an intermediate diagnostic script was corrected. Browser
logs redact disposable fixture passwords. Synthetic screenshots live under
.cache/web-screenshots. Physical devices and true GPS were not tested.
