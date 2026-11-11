# AUTH-FIX-03 Handoff - Live backend registration and seeded-account verification

**Owner:** Project lead (user)
**AI agent:** Codex
**Branch / PR / Issue:** LOCAL-MVP direct user assignment; no Git repository
**Date:** 2026-10-10T05:05:01.920601+00:00
**Status:** unverified (not merged; human review pending)

## Summary

Execute real FastAPI API tests and startup smoke, including test-account creation and reuse.

Checks failed or could not run. Read checkpoint journal before retry.

## Source state

Live FastAPI tests and account-aware smoke are written. Executed checks failed safely due to missing backend packages. Actual account tool also could not reach FastAPI; no real account or credentials file was created.

## Changed files

scripts/startup_smoke.py, docs/handoffs/AUTH-FIX-03.md

## API / schema / shared-contract impact

See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.
Root planning documents are preserved. User authorized core initialization.

## Actual tests and results

- cwd=backend; .venv/Scripts/python.exe -m pytest -q: failed.
  See the JSON journal for exit code and captured output.
- cwd=.; backend/.venv/Scripts/python.exe scripts/startup_smoke.py: failed.
  See the JSON journal for exit code and captured output.
- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.

## Known problems / incomplete criteria

Missing dependencies or failing checks keep this checkpoint unverified.
See docs/PROGRESS.md for current blockers and pending owner decisions.

## Integration notes and next agent instructions

Backend packages must be installed by an internet-enabled normal PowerShell. Manual browser sign-in remains separate.
Verify again: python scripts/checkpoint.py finish AUTH-FIX-03

## Security/privacy notes

Disposable smoke DB; do not overwrite working accounts or store tokens in handoff.
