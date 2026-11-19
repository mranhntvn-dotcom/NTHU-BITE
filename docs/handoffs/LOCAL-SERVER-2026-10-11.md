# LOCAL-SERVER-2026-10-11 — local service startup

**Assignment:** User reported the unavailable local service after starting web.
**Branch:** Existing `feature/food-discovery-sorting`; prior dirty work preserved.
**Status:** Local snapshot service running; source correction ready for review.

## Result and changed files

Expo was already listening on 8081; backend port 8000 had no service.
Started the current matching Food backend on loopback port 8000 against a private
copy of the saved SQLite database. The login page expected 0004 although the API
requires 0005. `apps/client/app/login.tsx` now accepts 0005, reusing the exact
previously approved Lead Auth correction recorded in INTEGRATION-CYCLE-001.
No authentication policy, API contract, navigation or dependency changed.

Added this handoff and `docs/PR_LOCAL_SERVER_2026-10-11.md`. Ignored runtime
helpers/records/logs/screenshots are under `.local/runtime-local-server/`.
No existing worktree was merged, reset or overwritten; no push was performed.

## Data and process ownership

Original `backend/data/bite.db` remains 0004. SQLite's backup API produced a
separate snapshot, upgraded with the existing `migrate_database` helper and
verified preservation of all original columns/rows, integrity and foreign keys.
Snapshot media uses a separate directory (the original contained zero files).
Original database SHA256/revision and media hashes were verified unchanged after
the browser check. No saved-database upgrade or original media write occurred.

Current backend PID: 16008; frontend's existing PID: 24364. PIDs can change.
Do not stop a process using these historical numbers without checking ownership.
Services remain running for the user's browser at `http://localhost:8081`.

Runtime database/media:
`D:/NTHU-BITE/.local/runtime-local-server/session-dba80efa5a2c/`.
Metadata and launch PID: `.local/runtime-local-server/runtime.json`.
New user actions persist in this snapshot, not in the original demo database.
Do not migrate or copy it back automatically. The snapshot contains private
account data; keep all runtime artifacts ignored and local.

If this specific snapshot backend has stopped and 8000 is free, restart from
repository root with:

```powershell
& .\backend\.venv\Scripts\python.exe -B .local/runtime-local-server/start.py start
```

The standard `run-local.ps1` upgrades the original saved DB when needed and is
not the restart procedure for this isolated runtime.

## Actual verification

- `npm.cmd test`: 40 passed.
- `npm.cmd run typecheck` and `npm.cmd run lint`: passed.
- `node .local/runtime-local-server/smoke.mjs`: real headless Edge at 390px
  against the existing Expo server and new snapshot API. Three checks passed:
  healthy 0005 login without the unavailable warning; synthetic registration
  and authenticated Discover with eight DEMO dishes; logout to healthy login.
  No browser page errors. Test account/session changes are confined to snapshot.
- Live API health: HTTP 200, `{"status":"ok","schema_version":"0005"}`.
- `git diff --check`: passed, with existing line-ending notices.

Not run: backend regression suite, full integration journeys, native/device QA,
GPS, new web export or public deployment. This startup check does not establish
full integrated release acceptance. Other pending work in the project status
remains pending; the root saved DB still requires a separately approved upgrade.
