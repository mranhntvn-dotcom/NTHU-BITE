# SHARED-WINDOWS-LAUNCHER Handoff — Windows launcher schema check

**Owner:** Shared tooling
**AI agent used:** Claude
**Branch / PR / Issue:** `fix/windows-launcher`, direct leader assignment (no Issue)
**Date:** 2026-12-23
**Status:** Ready for Review
**Base commit:** `477a3c4`
**Shared changes and approval links:** `scripts/run-local.ps1`, `scripts/test_run_local.py`. The leader
asked for this fix in a Claude Code conversation.

## Summary

`scripts/run-local.ps1` expected schema `0017`, but the project uses `0019`. It rejected a healthy
backend and could not finish a normal start.

- The launcher now reads the required schema from the newest file in `backend/migrations/versions`.
- If port 8000 has a NTHU BITE backend with another schema, the message names both versions.
- The package check also covers `httpx`, `numpy`, `onnxruntime` and `tzdata`.
- The backend has 100 readiness checks instead of 20, for slower first starts.
- New tests fail if the launcher gets a fixed schema number again, or if the backend, the migration
  helper or the test account helper falls behind the newest migration.

## API / schema / shared-contract impact

None.

## Actual tests and results

- Before the fix, the launcher rejected a healthy `0019` backend on port 8000.
- After the fix, in an isolated clone: an empty database started in about 10 s, and a copy of the saved
  database started in about 8 s. A second run reused the running backend.
- A stand-in server that reported schema `0017` produced the new message.
- `scripts/test*.py` and `ml/tests`: 119 passed, 4 skipped, 2 failed. The two avatar size failures were
  present before this branch.
- Not run: `-Setup` installation, and starting Expo from the launcher (Expo was already running).

## Known problems / follow-up

- `tzdata` enters `requirements.txt` in the `feature/bibi-windows-fixes` pull request. Until that is
  merged, `-Setup` on a new Windows machine reports `tzdata` as missing. Merge that one first.
- A new database has no menus until the catalogs are imported.

## Security/privacy notes

None. The launcher still never stops a process it did not start.
