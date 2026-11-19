# SHARED-NOTIFICATIONS-PLAN - proposal handoff

**Owner:** shared; proposed B/Social and C/Together implementation/review
**AI:** Codex; apple-design skill used for interaction/presentation principles
**Branch / Issue:** team/development-baseline; direct assignment, no Issue
**Date:** 2026-10-14
**Original status:** Ready for Review; documentation only, runtime not implemented
**Scope/base:** shared documentation; preserved other tasks' README/docs index/APP_DESCRIPTION/handoff edits

Historical planning handoff. Later V2 implementation/current contract supersedes its unimplemented statements. No PR/commit/push/merge was performed in the original planning task.

## Summary and files

Inspected code and wrote [the proposal](../features/SHARED-NOTIFICATIONS-PLAN.md): notification center, group/object dots, persistent server read state, Social/Together event producers, foreground polling. Distinguished unread from pending actions, unseen feed, and OS push. Included event matrix, proposed API/schema, privacy/races/rollback, paths/order/acceptance.

- docs/features/SHARED-NOTIFICATIONS-PLAN.md: proposal for review.
- docs/handoffs/SHARED-NOTIFICATIONS-PLAN.md: this handoff.

## Impact

No runtime/API/database/token/navigation change. Proposed contracts were unapproved at planning time. Route/privacy needs High leader/affected-owner approval; additive API/schema/shared components Medium review. Do not edit ownership or settle OPEN choices silently.

## Actual checks at planning time

- Read tab/layout/API types/useResource/Social/Connections/Together router-models/MemoryAlbum; compared rules/decisions/ownership.
- git diff --check: Passed; only another task's README LF/CRLF warning.
- Read-only Python using backend virtualenv: UTF-8/local links/final newline/whitespace passed for both new docs.
- Python/API/migration/client tests/typecheck/lint/build/manual UI: **Not run**, documentation-only proposal.

## Original limitations and next steps

No working notifications/dots existed yet. Decide scope/push/feed/read/lifecycle/retention/pending-invitation import; assign new module/shared paths and recheck actual migration head. Review first, then create a bounded implementation task with approvals. Proposals do not become AGREED decisions automatically. Preserve other uncommitted work; no switch/pull/stash in mixed workspaces.

Prepared PR description: Propose notification center/unread signals on existing Social/Together flows, contracts/access/assignment/test criteria. Documentation only, unchanged app behavior. Validation: diff/content checks.

## Security

List/read/summary bind current user; a notification never grants target access. Recheck block/current album rights, avoid private captions/photos/GPS, preserve avatar reader policy, clear account-switch cache. No push/cloud added.
