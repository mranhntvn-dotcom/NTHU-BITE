# Fix login readiness for the current local API

The login screen displayed “The local service is unavailable” when receiving a
healthy schema 0005 response because it still expected 0004. Apply the exact
previously approved Lead readiness correction to the current client so that it
recognizes the matching backend. No API/schema or authentication policy changes.

Validation: 40 client tests, TypeScript typecheck, lint and `git diff --check`
passed. Real Edge confirmed healthy login, registration/Discover and logout
against a locally running snapshot backend. Original saved DB remains unchanged
at 0004; native devices and full backend/integration regressions were not run.

Operational details: [local server handoff](../../handoffs/LOCAL-SERVER-2026-10-11.md).
The private runtime database/media/logs are ignored and excluded from the PR.
