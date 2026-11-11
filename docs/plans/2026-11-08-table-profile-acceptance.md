# Table and Profile acceptance plan

**Goal:** Verify the existing Table/Profile slice, repair reproducible defects and
prepare reviewable evidence before the 24 November pitch.

**Authorization:** Direct follow-up to the Table/Profile task list, 2026-11-08.
Execute inline without delegated agents or another approval round. Preserve the
mixed branch and saved data; do not commit, push, merge or deploy.

**Contracts:** `docs/features/SHARED-TABLE-PROFILE.md` and
`docs/features/SHARED-PROFILE-BANNER.md`. Keep APIs, schema, privacy and sample
wardrobe scope. Phone acceptance, human review and the TA metric cannot be
substituted by browser tests.

## Tasks

- [x] Capture baseline file hashes and original database hash. Use disposable
  migrated SQLite databases and synthetic accounts for all writes.
- [x] Run existing backend tests and client tests/types/lint. Review uncovered
  Table capacity/retry/chat-revocation, attendance and Profile access cases.
- [x] Add focused Python regression/acceptance tests for missing cases; reproduce
  any defect before making the smallest authorized fix. Likely paths:
  `backend/tests/test_table_profile_acceptance.py`, Table/Profile components and
  their existing feature-local backend modules, only when evidence requires it.
- [x] Export web and Android; run Table/Profile, banner and Club browser checks
  against the actual exported client and disposable FastAPI. Inspect screenshots.
  Include narrow layouts, long input, keyboard access, failure/retry and privacy.
- [x] Run a real TCP startup smoke test, asset validation and Python source metrics.
  Compare original data and file hashes. Run owner scope checks against origin/main.
- [x] Create `docs/handoffs/SHARED-TABLE-PROFILE-ACCEPTANCE.md` and
  `docs/archive/prs/PR_TABLE_PROFILE_ACCEPTANCE.md` with actual commands/results, task-specific
  changes, integration boundaries and a device/human acceptance matrix.

No new garment assets, economy, personal modeling or shared-memory policy is
included. Do not refactor unrelated source or manufacture ownership approval.

## Execution notes

The new maximum-date test reproduced an unhandled overflow before the fix.
Sixteen new backend cases and three new browser gates now pass. The full integrated
runner passes 308 backend / 34 script / 63 client tests with 3 Windows-only skips.
Targeted fixes resolved 26 existing Table/Profile/import lint errors. The banner
browser check now creates disposable fixtures via
`scripts/generate_banner_fixtures.py`, removing reliance on an earlier ignored cache.
Physical-device, human-review and TA acceptance are documented as pending in the
handoff. Execution stayed inline with no commit/push/merge or saved-data migration.
