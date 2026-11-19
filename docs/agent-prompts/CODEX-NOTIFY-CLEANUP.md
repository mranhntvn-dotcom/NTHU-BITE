# CODEX-NOTIFY-CLEANUP — Fewer, smarter notifications

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19, no GitHub Issue.
**Branch / tree:** work only in the worktree you were started in. Do not commit, push or merge.

## Goal (leader's words)
"The bell notifies things that are not needed, e.g. when I myself update something. Also improve how the app knows a notification was received/seen."

## Facts found by the lead (verify, do not trust blindly)
- `backend/app/modules/notifications/interface.py:emit` already skips `recipient == actor`.
- `emit_progress` (same file) deliberately writes notifications **to the owner** for their own actions:
  `progression/quests.py:109,167` (`quest_completed`), `progression/service.py:52` (`level_up`), `:221` (`unlock`).
  These are the self-caused notifications the leader sees after saving a plan, logging a meal, opening a table, etc.
- Reading: rows get `read_at` only through `POST /notifications/read` (ids) and `/notifications/read-all` (watermark) in `notifications/router.py:199-225`; client side in `apps/client/src/notifications/NotificationProvider.tsx` and `apps/client/app/notifications.tsx`.

## Acceptance
1. Actions a user does themselves never create an inbox/bell notification for that user. Rewards (quest done, level up, unlock) are shown as immediate in-app feedback (toast or existing reward UI) at the moment of the action instead, if the response already carries the reward; otherwise just not notified. Existing self-rows in a database are hidden from counts and lists (no destructive migration).
2. A notification counts as seen when the user actually opens its target: opening a post, a table, a chat conversation, or the connections panel marks the matching unread rows for that target as read, without the user pressing "mark all". Opening the inbox list itself does not mark everything read.
3. Unread badge counts update right after such a visit (no full reload).
4. Authorization: a user can only mark their own rows; marking an unknown or foreign target is a no-op, not an error leak.
5. Tests: backend pytest for (a) no self notification for each `emit_progress` path, (b) target-based read marks only the caller's rows of that target, (c) counts exclude legacy self rows. Client unit test where logic is pure.

## Allowed files
- `backend/app/modules/notifications/**`, `backend/app/modules/progression/quests.py`, `backend/app/modules/progression/service.py`
- `backend/tests/` (new or existing notification/progression tests)
- `apps/client/src/notifications/**`, `apps/client/app/notifications.tsx`, `apps/client/src/api/client.ts` (notification calls only), `apps/client/src/api/types.ts` (notification types only)
- The screens that open a target, only to call the "seen" hook: `apps/client/app/post.tsx`, `apps/client/app/chat.tsx`, `apps/client/src/table/**` (one call each, no other edits)
- `docs/API.md` (notification section), `docs/handoffs/CODEX-NOTIFY-CLEANUP.md`

## Contract
- If you add an endpoint, prefer `POST /api/v1/notifications/read-target` with body `{"target_type": str, "target_id": str}` returning the existing `Summary`. Validate lengths like the existing inputs. Document it in `docs/API.md`.
- Do not change other modules' public interfaces.

## Checks
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- Removing progress notifications breaks a feature that reads them (e.g. Club Pass history) — report what depends on them.
- You need a schema migration.

## Handoff
Write `docs/handoffs/CODEX-NOTIFY-CLEANUP.md`: what changed, actual test output, what was not verified, risks.
