# AUTH-FIX-02 Handoff - Local startup and real-API test-account provisioning

**Owner:** Project lead (user)
**AI agent:** Codex
**Branch / PR / Issue:** LOCAL-MVP direct user assignment; no Git repository
**Date:** 2026-10-10T05:05:01.919911+00:00
**Status:** verified (not merged; human review pending)

## Summary

One PowerShell launcher for backend/client and a reusable test account created through existing API, with generated local credentials.

Listed provisioning HTTP, Windows preflight and parser checks passed. Full startup and actual account creation remain AUTH-FIX-03, blocked by backend packages.

## Source state

Launcher, API-based account provisioning, 11 local HTTP provisioning tests and Windows preflight tests. Account creation against FastAPI remains unverified until dependencies are installed.

## Changed files

scripts/run-local.ps1, scripts/create_test_account.py, scripts/test_test_account.py, docs/RUNNING.md, scripts/test_run_local.py, scripts/verify_local.py

## API / schema / shared-contract impact

See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.
Root planning documents are preserved. User authorized core initialization.

## Actual tests and results

- cwd=.; python -m unittest discover -s scripts -p test_test_account.py -v: passed.
  See the JSON journal for exit code and captured output.
- cwd=.; powershell.exe -NoProfile -Command $t=$null; $e=$null; [System.Management.Automation.Language.Parser]::ParseFile((Join-Path (Get-Location) 'scripts/run-local.ps1'),[ref]$t,[ref]$e) | Out-Null; if ($e.Count) { $e | Out-String | Write-Output; exit 1 }; Write-Output 'PowerShell parser: PASS': passed.
  See the JSON journal for exit code and captured output.
- cwd=.; python -m unittest discover -s scripts -p test_run_local.py -v: passed.
  See the JSON journal for exit code and captured output.
- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.

## Known problems / incomplete criteria

Missing dependencies or failing checks keep this checkpoint unverified.
See docs/PROGRESS.md for current blockers and pending owner decisions.

## Integration notes and next agent instructions

Run launcher from user PowerShell with internet using -Setup. Record live backend and account checks in AUTH-FIX-03.
Verify again: python scripts/checkpoint.py finish AUTH-FIX-02

## Security/privacy notes

Never reset existing accounts; random test password stored in ignored .local file; no role bypass.
