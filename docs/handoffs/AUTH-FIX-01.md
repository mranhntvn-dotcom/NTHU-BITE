# AUTH-FIX-01 Handoff - Actionable web sign-in and registration errors

**Owner:** Project lead (user)
**AI agent:** Codex
**Branch / PR / Issue:** LOCAL-MVP direct user assignment; no Git repository
**Date:** 2026-10-10T04:56:28.750783+00:00
**Status:** verified (not merged; human review pending)

## Summary

Expose backend availability and field validation without changing auth policy. Verify client types, lint, web build and Node tests.

Listed automated checks passed; manual UI/review remains separate.

## Source state

See checkpoint scope.

## Changed files

apps/client/app/login.tsx, apps/client/src/auth, apps/client/tests/auth-form.test.mjs

## API / schema / shared-contract impact

See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.
Root planning documents are preserved. User authorized core initialization.

## Actual tests and results

- cwd=apps/client; npm.cmd test: passed.
  See the JSON journal for exit code and captured output.
- cwd=apps/client; npm.cmd run typecheck: passed.
  See the JSON journal for exit code and captured output.
- cwd=apps/client; npm.cmd run lint: passed.
  See the JSON journal for exit code and captured output.
- cwd=apps/client; npm.cmd run export:web: passed.
  See the JSON journal for exit code and captured output.
- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.

## Known problems / incomplete criteria

Missing dependencies or failing checks keep this checkpoint unverified.
See docs/PROGRESS.md for current blockers and pending owner decisions.

## Integration notes and next agent instructions

Run AUTH-FIX-02; real API auth remains blocked until backend dependencies exist.
Verify again: python scripts/checkpoint.py finish AUTH-FIX-01

## Security/privacy notes

No auth bypass, password logging or new permissions.
