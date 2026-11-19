# CODEX-NOTIFY-CLEANUP handoff

**Owner** Codex, direct leader assignment dated 2026-11-19  
**Branch** `agent/codex-notify`, starting at `702c567d` (`origin/main`)  
**Status** Client hook wiring implemented. Live UI verification is pending.  
**Shared scope** [Direct task assignment](../agent-prompts/CODEX-NOTIFY-CLEANUP.md) and lead follow-up approval for hook calls in `ConnectionsPanel.tsx` and `ChatView.tsx`. The authenticated endpoint is a Medium-impact API addition for affected-owner review.

## Summary

Quest settlement, direct quest claims, level grants and unlock grants produce no
self-addressed notification rows. The visibility filter excludes historical
self-addressed rows from inbox pages, foreground delivery and counts while
preserving the rows. Club Pass uses progression endpoints for history and shows
the existing Reward Receipt when the claim response carries XP, coins, level
changes and unlocks. Ordinary action responses that omit reward data produce
no reward notice.

Post and table details send the exact target after loading it while focused.
Full-screen chat acknowledges after a successful conversation lookup, and the
focused desktop pane uses its already-loaded conversation. The focused
Connections panel acknowledges matching unread targets for the people and
reconnection requests it shows. A displayed person opened by deep link can be
acknowledged before the notification summary arrives. The read response
updates the bell summary and clears a matching foreground banner. Opening the
notification inbox still leaves its entries unread until a target visit or
explicit read action.

## Changed files

- `backend/app/modules/notifications/{interface,router}.py` removes the self-only producer, filters legacy rows and adds the target read.
- `backend/app/modules/progression/{quests,service}.py` removes the four progression notification calls.
- `backend/tests/{test_notification_visibility,test_progression}.py` covers target ownership and access, input validation, idempotence, legacy self rows and progression rewards.
- `apps/client/src/notifications/` adds the focus hooks, target matching, provider mutation and two unit tests.
- `apps/client/app/{post,chat}.tsx` and `apps/client/src/table/TableDetails.tsx` connect the hooks at the allowed entry points.
- `apps/client/src/components/ConnectionsPanel.tsx` and `apps/client/src/chat/ChatView.tsx` call the existing hook for the additional approved entry points.
- `apps/client/src/api/client.ts` and `docs/API.md` add the notification call and contract.

## API and security

`POST /api/v1/notifications/read-target` accepts an exact `target_type` and
`target_id`, bounded to 16 and 100 characters respectively. The authenticated
request updates only the recipient's visible unread rows in one database
statement. Unknown or inaccessible targets return the existing caller Summary.
Live OpenAPI describes the route and body validation. The checked-in OpenAPI
snapshot is outside the assignment's allowed paths. No schema migration or
dependency changes are required.

The implementation uses the existing Pydantic field constraints, SQLAlchemy
update statement pattern and Expo Router focus lifecycle. [FastAPI fields](https://fastapi.tiangolo.com/tutorial/body-fields/), [SQLAlchemy updates](https://docs.sqlalchemy.org/en/20/tutorial/data_update.html#the-update-sql-expression-construct), [Expo Router focus](https://docs.expo.dev/versions/latest/sdk/router/#usefocuseffecteffect).

## Follow-up checks

The three requested commands ran in `apps/client` after the two call-site edits.

- `npm run typecheck` ran `tsc --noEmit` and exited 0 without diagnostics.
- `npm run lint` ran `eslint app src` and exited 0 with
  `24 problems (0 errors, 24 warnings)`, matching the initial warning count.
- `npm test` ran `node --test tests/*.test.mjs` and exited 1 with
  `tests 24`, `pass 23`, `fail 1`. The failing file was `tests/api.test.mjs`.
  Running that file with `--test-isolation=none` reported `pass 15`, `fail 1`
  and identified `real localhost HTTP round trip sends login JSON and authenticated filters` at line 156.
  The listener failed with `Error: listen EPERM: operation not permitted 127.0.0.1`.
- `node --test --test-isolation=none --test-skip-pattern='^real localhost HTTP round trip' tests/*.test.mjs src/notifications/activity.test.mjs`
  exited 0 with `tests 133`, `pass 133`, `fail 0`.
- A temporary render check with simulated route focus exercised visible
  connection targets, the focused person before the summary arrives, and the
  selected desktop conversation. It went from `pass 0`, `fail 3` before the
  edits to `pass 3`, `fail 0` afterward. It did not use a live browser or API.
- The scope checker used the `social` owner, `origin/main`, and the approved
  shared paths including the desktop pane. It exited 1 with
  `BLOCKED [shared] docs/agent-prompts/CODEX-NOTIFY-CLEANUP.md`. The brief
  was already untracked at startup.
- Backend tests and manual browser and native flows were not rerun in this
  follow-up. During the initial assignment Chromium exited 1 with
  `sandbox_host_linux.cc:41` and `shutdown: Operation not permitted (1)`.

## Initial assignment checks

Logs are under `.cache/codex-notify-cleanup/` in this worktree.

- `cd backend && ../.venv/bin/python -m pytest -q` reached the 30-second
  watchdog with empty stdout and stderr (exit 124, `backend-required.log`).
  A diagnostic run showed AnyIO waiting in Starlette's `TestClient` startup
  and in `selectors.py:452`. The sandbox also returned `PermissionError:
  [Errno 1] Operation not permitted` for an asyncio-style socketpair write.
  The temporary `pytest_notify_poll.py` caps epoll waits at 1 ms.
- `cd backend && PYTHONPATH=../.cache/codex-notify-cleanup ../.venv/bin/python -m pytest -p pytest_notify_poll -q`
  exited 0 with `686 passed, 1 warning in 319.01s (0:05:19)`
  (`backend-full-poll.log`). The warning was Starlette's deprecated
  `anyio.abc.BlockingPortal` alias. The shim affects only the local test
  command. The focused notification and progression suite also printed
  `33 passed, 1 warning in 14.16s` (`backend-focused.log`).
- `cd apps/client && npm run typecheck && npm run lint && npm test` exited 1.
  Typecheck exited 0 with no diagnostics. Lint exited 0 and printed
  `24 problems (0 errors, 24 warnings)`. The Node runner printed
  `tests 24`, `pass 23`, `fail 1` (`client-required.log`).
  The failing `tests/api.test.mjs` subtest printed `Error: listen EPERM:
  operation not permitted 127.0.0.1` on its localhost round trip
  (`client-api-diagnostic.log`).
- `node --test --test-isolation=none src/notifications/activity.test.mjs`
  from `apps/client` printed `tests 2`, `pass 2`, `fail 0` (exit 0,
  `client-notifications.log`). The standard npm glob covers `tests/`.
- `node --test --test-isolation=none --test-skip-pattern='^real localhost HTTP round trip' tests/*.test.mjs src/notifications/activity.test.mjs`
  from `apps/client` printed `tests 133`, `pass 133`, `fail 0` (exit 0,
  `client-without-listener.log`).
- Ruff for the edited backend files printed `All checks passed!`.
  `git -c core.whitespace=cr-at-eol diff --check` exited 0 with no output.
  The whitespace setting accounts for the router's existing CRLF endings.
- The scope checker used the `social` owner, `origin/main` and the exact
  shared paths in the task. It exited 1 with
  `BLOCKED [shared] docs/agent-prompts/CODEX-NOTIFY-CLEANUP.md`. The brief
  was already untracked at startup. See `scope.log`.

## PR description draft

**Reduce bell noise and record notification reads by target**

Suppress self-addressed progression notification writes and filter historical
self rows. Use the recipient-scoped target read to update the badge when users
open posts, tables, conversations, or matching targets in the Connections
panel. Backend and client tests cover the visibility, reward and read rules.
Run the localhost round trip and verify badge updates in the live UI before
integration.
