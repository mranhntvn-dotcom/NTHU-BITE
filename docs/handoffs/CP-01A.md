# CP-01A Handoff - SQLite migration DDL and relational constraints

**Owner:** Project lead (user)
**AI agent:** Codex
**Branch / PR / Issue:** LOCAL-MVP direct user assignment; no Git repository
**Date:** 2026-10-09T19:44:31.294199+00:00
**Status:** verified (not merged; human review pending)

## Summary

Authoritative v1 SQLite schema shared with Alembic and executable standard-library constraint tests.

Listed automated checks passed; manual UI/review remains separate.

## Source state

See checkpoint scope.

## Changed files

backend/migrations/schema_v1.py, backend/migrations/versions/v0001_initial.py, backend/tests/test_schema.py

## API / schema / shared-contract impact

See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.
Root planning documents are preserved. User authorized core initialization.

## Actual tests and results

- cwd=backend; python -m unittest discover -s tests -p test_schema.py -v: passed.
  See the JSON journal for exit code and captured output.
- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.

## Known problems / incomplete criteria

Missing dependencies or failing checks keep this checkpoint unverified.
See docs/PROGRESS.md for current blockers and pending owner decisions.

## Integration notes and next agent instructions

Finish FastAPI/auth CP-01; Alembic wrapper still needs its dependency and API checks.
Verify again: python scripts/checkpoint.py finish CP-01A

## Security/privacy notes

Real foreign keys, restricted canteen deletion, user/session cascade, integer positive prices.
