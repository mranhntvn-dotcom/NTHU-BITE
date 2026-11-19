# SHARED-SOCIAL-TOGETHER-V2-PLAN - proposal handoff

**Owner:** shared, coordinated A/Food, B/Accounts-Social, C/Together
**AI:** Codex; apple-design for interactions/motion
**Date:** 2026-10-14, updated2026-10-15
**Branch/base:** team/development-baseline, a700d9e; direct assignment, no Issue
**Original status:** Ready for Review, documentation only

Historical planning task: no new branch/PR/commit/push/merge/local migration. Later [V2 contract](../features/SHARED-SOCIAL-TOGETHER-V2.md) supersedes unresolved/unimplemented statements here.

## Summary

Recorded avatar crop, post ratio/camera/purposes, likes/comments/polls, venue-bound mutual GPS/two-photo Together, card reveal/flames. User answered: invalid GPS stays pending; both GPS/photos required; keep streak rules; blog 4:5. Mandatory canteen, counterpart-approved change, optional once-only own shop even after meal. Recorded answers in DECISIONS/plan.

## Files

- docs/features/SHARED-SOCIAL-TOGETHER-V2-PLAN.md: flows/UI/feasibility/API-schema/owners/dependencies/migration/OPEN/tests.
- docs/features/SHARED-NOTIFICATIONS-PLAN.md: cross-link/expanded event scope; not a claim of runtime implementation.
- DECISIONS.md: dated requirements and confirmed answers, separating V2 requirements from V1 implementation.
- This handoff.

Preserved README/docs index/APP_DESCRIPTION and previous work. No policy/ownership/code/API/database/config changes in this planning task.

## Impact, security, originally pending choices

High-impact completion/privacy/config needs leader/A/B/C detailed contract approval. Do not re-ask answered GPS/completion/streak/4:5 choices. Originally OPEN: radius/sources/TTL/polls/moderation, canteen changes after GPS/photo/completion, locked-shop conflicts, pending V1, retention. Current contract resolves selected choices. No broader avatar readership or automatic public meal boxes. Camera UI/tickets are not absolute anti-forgery/GPS proof.

## Actual checks at planning time

- Read AvatarEditor/PhotoComposer/BitePhoto, Social schema/model, Food model, Together router/locations/policy, location adapter, app config/shared Screen; compared contracts/ownership.
- Consulted official Expo SDK55/Reanimated sources linked in plan.
- git diff --check: Passed, only previous-task README LF/CRLF warning.
- Read-only Python: UTF-8/local links/fences/final newlines passed for four docs; whitespace checked for three plan/handoff docs.
- Python/API/migration/client tests/typecheck/lint/build/manual UI: **Not run**, documentation only.
- Did not run scope CLI under a fictitious owner: shared docs has no shared CLI option. Manually checked the four named files; preserved unrelated work; no misleading base/exemption.

## Next steps and prepared PR

Review/resolve remaining OPEN and assign exact allowed paths. No invented venue coordinates, relabeled legacy camera images, or recredited history. Recheck migration head at implementation.

Prepared PR: Record Social/Together V2 requirements for crop/camera/purposes/interactions/venue GPS/two-photo completion, card/flame motion, notification integration, settled choices, remaining contract review, migration/tests. Documentation only.
