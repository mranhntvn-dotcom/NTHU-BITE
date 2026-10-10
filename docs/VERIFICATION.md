# Verification evidence

Consolidated local run: docs/checkpoints/CP-06A.json.
Latest execution after the authentication fix: 56 Python unit tests + 31 Node
tests = 87 local behavioral tests. Local HTTP test servers verify transport and
provisioning behavior; they do not substitute for real FastAPI or password hashing.

| Gate | Actual result | Evidence |
| --- | --- | --- |
| Durable checkpoints | 7 tests pass, including interruption saved as unverified | CP-00, CP-06A |
| SQLite DDL | 8 tests pass | CP-01A, CP-06A |
| Auth rate limiter | 4 tests pass, including concurrency | CP-01B, CP-06A |
| Planner | 12 tests pass, including 100 exhaustive-search comparisons | CP-02, CP-06A |
| Supplied-data import/bootstrap | 11 tests pass, including rollback/no overwrite/failed DDL | CP-03A, CP-06A |
| API transport | 13 tests pass, including real localhost HTTP | CP-04A, CP-06A |
| Client session lifecycle | 11 tests pass | CP-04B, CP-06A |
| Amount input | 2 tests pass | CP-06A |
| Account-form validation and safe errors | 5 tests pass | AUTH-FIX-01, CP-06A |
| Local API test-account provisioning | 11 tests pass against disposable HTTP test server | AUTH-FIX-02, CP-06A |
| Windows launcher preflight | 3 tests pass; PowerShell parser pass | AUTH-FIX-02, CP-06A |
| Python/TS syntax and JSON | Pass; TS syntax is not TS typecheck and excludes TSX | CP-06A |
| Existing SQLite file | Read-only integrity pass, revision 0001, all four tables empty | CP-06A |
| FastAPI/API/Alembic wrapper | Blocked: packages/test runner unavailable | CP-01, CP-03, CP-06 |
| Ruff | Blocked: unavailable | CP-06 |
| Strict TypeScript / lint / Expo export | All executed and passed after user installed client dependencies | AUTH-FIX-01 |
| Full startup smoke / OpenAPI export | Blocked: packages unavailable | CP-06 and handoff |
| Actual test account | Attempt blocked: backend unavailable; no account/credentials created against live API | AUTH-FIX-03, AUTH-SIGNIN handoff |
| Manual browser/phone | Not run | MANUAL_TESTS.md |

These results do not establish full MVP completion. Source and tests can resume
using only repository files; install/start commands are in RUNNING.md.
No passing test result is inferred from source code or documentation.
