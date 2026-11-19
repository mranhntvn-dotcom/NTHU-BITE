# BUG — Avatar Studio client tests fail on Windows and standard backend/.venv setups

**Found by:** Trí, 2026-11-15, Windows / Node test runner

## Steps
1. Run `cd apps/client && npm test`.

## Expected
All client unit tests run and pass.

## Actual
```
✖ random looks obey the real v3 catalog and keep body type, height, pose and revision (5.7702ms)
✖ body switching applies only untouched defaults and preserves owner height/pose/revision (20.5527ms)
✖ style sets put the current body first without restricting either body (4.0493ms)
✖ None restores separates after a dress, clears optional layers and never removes shoes (3.216ms)
✖ every published v3 icon has a registered 256px PNG within 40 KB (25.6915ms)
  Error: spawnSync D:\D_Drive\Hoc\NTHU\I2p\TienAnh\.venv\bin\python ENOENT
      at Object.spawnSync (node:internal/child_process:1160:20)
```

## Root Cause
Both `avatar-studio-catalog.test.mjs` and `avatar-studio-icons.test.mjs` hardcoded `path.join(root, '.venv/bin/python')`.
On Windows (and standard developer setups following `TEAM_WORKFLOW.md` where the venv is located at `backend/.venv`), the binary is `backend/.venv/Scripts/python.exe`.

## Fix
Added a cross-platform `pythonBin(root)` helper in both test files that checks:
1. `process.env.BITE_TEST_PYTHON`
2. `backend/.venv/Scripts/python.exe` (Windows) or `backend/.venv/bin/python` (POSIX)
3. `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python` (POSIX)
4. System fallback `python` (Windows) or `python3` (POSIX)

## Verification
- Client tests: `cd apps/client && npm test` -> **121 passed, 0 failed**.
- Client typecheck: `cd apps/client && npm run typecheck` -> **Passed with 0 errors**.
- Client lint: `cd apps/client && npm run lint` -> **Passed with 0 errors** (24 warnings).

## Merge note (2026-11-19)
- The helper now lives once in `apps/client/tests/python-bin.mjs`; both tests import it.
- The Python 3.14 SQLAlchemy monkeypatch in `backend/app/__init__.py` was dropped. Instead `SQLAlchemy` is pinned to 2.0.58, which handles `X | None` on Python 3.14 (2.0.40 raised `TypeError: descriptor '__getitem__' requires a 'typing.Union' object`). Re-run `pip install -r backend/requirements.txt`.
