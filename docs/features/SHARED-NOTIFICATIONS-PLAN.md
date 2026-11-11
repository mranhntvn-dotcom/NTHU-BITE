# Notifications and unread-state proposal

**Implementation update; 2026-10-15:** implemented with Social/Together V2 following the leader's instruction to complete the changes. Selected: in-app/foreground polling, exact-content or explicit acknowledgement, no mark-all merely on tab visit. [Current contract](SHARED-SOCIAL-TOGETHER-V2.md) and [implementation handoff](../handoffs/SHARED-SOCIAL-TOGETHER-V2.md) supersede historical proposals/unimplemented statements below.

Original date:2026-10-14. Original status: **proposal for review, not implemented**. Direct request (English translation): "Plan notifications and show red dots on unread items like social media apps." No GitHub Issue supplied.

Same-day addition: expanded Social/Together requirements are in [V2 plan](SHARED-SOCIAL-TOGETHER-V2-PLAN.md). GPS-mode V2 completion needs two valid venue confirmations and two camera photos; completion notification occurs then. GPS/photo progress, likes/comments/polls extend the event scope for review. The old flows below are not the entire V2 requirement.

## Goal and original code inspection

Help users notice activity, open the right target, and retain read state across reloads/devices using local/LAN FastAPI/SQLite without paid/cloud services.

At original inspection: Friend/Follow/Block, Together/Memories/feeds existed, but notification models/APIs/read receipts/tab badges did not. BiteTabBar.tsx custom mobile/sidebar navigation meant Expo tabBarBadge alone was insufficient. Together refreshed every 15s while focused; Social on focus; useResource was not an app-wide cache. Reuse transport/auth. Existing panels needed ID-based fetch/navigation for objects beyond page one. Likes/comments/DM/push were absent then; wider avatar readership was unapproved, so use initials.

## Proposed experience

Keep five tabs. Social/Together header bells open one authenticated Notifications screen: All/Unread, Today/Earlier groups, actor/time/short description, Mark all read.

| Location | Unread signal appears | Clears when |
| --- | --- | --- |
| Bell | At least one currently visible unread event | None remain |
| Social tab | Unread Friend/Follow activity | Social group read |
| Connections/Received | Unread request event | Exact request opened or explicitly acknowledged |
| Together tab | Unread session/Memory event | Together group read |
| Session | Unread updates for that session | Corresponding content viewed |
| Session Memories button | Unread partner contribution | Exact contribution viewed/acknowledged |
| Discover/Planner/Profile | No initial event source | Do not create dots from old data |

Proposed dots7-8dp at icon top-right with surface-colored outline, no layout shift. Unread rows have stronger type/subtle background/accessibility label, not color alone. Bell may use 1-99+ if selected; suggested tabs use dots, list uses counts. Reuse existing red through a reviewed semantic token, not a global palette change.

Optional foreground banner: tap to open, about 4s timeout, dismissible; dismissal does not mark read. No default sound/haptic/blinking. Honor reduced motion and reuse existing components.

## Initial event matrix

| Event | Recipient | Target |
| --- | --- | --- |
| Friend request | Recipient | Connections/Received/exact requester |
| Friend acceptance | Sender | Friends |
| New Follow | Followed user | Followers |
| Together invitation | Invitee | Exact session |
| Meal acceptance | Inviter | Session |
| Counterpart confirms first | Participant still needing confirmation | Confirmation area |
| Completion | Other participant, excluding actor | Session/actual streak result |
| Cancellation | Other participant | Cancelled session |
| Partner Memory | Other currently authorized participant | Exact album/contribution |

Emit only on successful transitions. Second confirmation in V1 emitted completion rather than obsolete confirm reminders; apply current V2 photo-completion timing. No self-notifications; immediate actor feedback remains local. Initial plan excludes unfriend/block/decline/unfollow notices.

New-feed unread is later work: suggested Friends/Following cursors, not one event per Community post. It needs user/feed cursors and current audience checks, not total-post counts or created_at alone. Initial Social dot means connection activity, not all unseen feed posts.

## Read semantics versus pending actions

- Server owns read_at; do not merely persist locally or clear on tab tap.
- Opening Notifications does not read everything. Tap/explicit Mark read acknowledges the selected item.
- Direct content views acknowledge only successfully displayed matching items. Long lists only acknowledge actually viewed items, not unloaded pages. Album page one does not read later Memories or unrelated session updates.
- Read is independent from handled: a viewed invitation stays pending until answered, with separate pending labels/counts.
- Mark-all uses a server-issued snapshot watermark; later arrivals stay unread. Client user IDs/read times are not authority.
- Tab/panel/row dots derive from the same IDs. Bell counts each once; never sum parent/child counts for the same event.
- Mark-read is idempotent. Failed writes require honest errors/retry and optimistic rollback; retain last data with stale status.
- Logout/account switch cancels requests/timers/banners/cache. Late responses cannot leak previous-account badges. Durable read state is in the database.

## Proposed backend/contracts

Propose backend/app/modules/notifications/, with ownership assigned after review. Social/Together use its public interface rather than internal routers/tables.

Proposed notifications fields: monotonic id, recipient_id, actor_id, kind, target_type, target_id, group_key, event_key, created_at, nullable read_at. Unique(recipient_id,event_key); recipient/read/id and recipient/target/id indexes support summaries/lookups.

Event keys identify transition occurrences, not just pairs: cancel/reinvite and unfollow/refollow differ from retries. Friendship/Follow originally lacked event IDs; design occurrence metadata within the transaction before producers. Business operation/notification share a transaction, interface never independently commits. Rollback leaves no notification. Accept/confirm retries must check before/after state, not emit whenever called.

These endpoints were proposals, not approved contracts at planning time:

| API | Proposed behavior |
| --- | --- |
|GET /api/v1/notifications?cursor=...&unread_only=...&limit=... |Cursor pagination, snapshot watermark, typed target |
|GET /api/v1/notifications/summary |Total unread, Social/Together groups, watermark; bound/filter detailed object counts |
|POST /api/v1/notifications/read |Bounded ID list, current-user events only |
|POST /api/v1/notifications/read-all |Up to server watermark, optionally grouped |

Read returns updated summary. Serialize/revalidate mutations; ignore expired-session responses so older summaries cannot overwrite new state. Validate cursor/limit/ID count, bound queries, reuse auth/error envelope, test concurrent insert pagination.

## Foreground refresh

One provider reuses API/auth, polls summary around 15s foreground, refreshes at login/resume/web visibility/Notifications open/relevant mutation. No new state/network library or one poller per tab. Stop on background/hidden/logout, avoid overlapping requests, bounded error backoff. Refresh relevant open screens and coordinate Together polling.

First history load updates badges without replaying old banners. Later banners need events after a session cursor, full pagination and ID deduplication; summary delta alone does not identify new events. Approximate one-poll-cycle detection is not instantaneous push. Devices/tabs converge on refresh.

Closed-app OS notifications, home-screen badges, meal reminders, timed streak warnings are separate. Agree device permissions/scheduling/local-cloud approach first. Foreground polling does not meet these needs; no push SDK/build changes in the initial phase.

## Access and lifecycle

List/summary/read apply only to current authenticated user. Never accept arbitrary recipient identity. Recheck target permissions both listing/opening. Payload/banner must not expose private photos/captions/raw GPS/tokens/credentials. Names follow existing permissions; do not widen avatar readers.

Proposed block removes interparty notifications from list/summary/banner. Unfriend removes inaccessible old Memory activity while session history follows participant policy. Deleted/inaccessible targets must not leave permanent unread dots; exclude from valid unread set and show generic unavailable if stale data is opened, without disclosing block reasons. Reconnect must not reintroduce invalidated activity as new. Owners review/test both list and summary lifecycle.

Migration is additive from actual head at implementation; do not preselect revision or edit old migrations. Do not seed all history. Decide separately whether existing pending invitations become initial events. Retention/deletion remains OPEN; no unapproved purge job or perpetual-retention promise.

## Assignment and implementation order after approval

1. Leader/B/C approve events/read/privacy/UI; assign shared/new module ownership; agree contract/migration with integrator.
2. Backend table/interface/list/summary/read, migration/privacy tests.
3. B integrates Friend/Follow; C integrates Together/Memory within transactions; retry/rollback/current-access tests without changing streak/GPS/Friend rules.
4. Frontend provider/bell/screen/dots; BiteTabBar/Connections/Together/MemoryAlbum and beyond-first-page targets. Add banners after unread correctness.
5. Three-account/restart/multi-session tests and review before merge. New-feed cursors/OS push remain later choices.

Expected paths: notification module, Social connections.py, Together router.py, shared registration/main.py/migration setup, new migration, client src/notifications/app/notifications/layouts/BiteTabBar/ConnectionsPanel/MemoryAlbum/Social/Together/API/types/possibly tokens, tests/contracts/OpenAPI/design/handoff. This is a reviewed scope proposal, not editing authorization.

Medium impact: additive APIs/schema/shared components. High: new route and block/revocation lifecycle, requiring leader/affected-owner plan approval under TEAM_WORKFLOW. Original planning changed no runtime/schema/auth/navigation and needed no Food/ownership-map changes.

## Acceptance/testing required at implementation

- B requests A: exactly one event; bell/Social/Received dots; C cannot see/read A's event.
- A views request: event read, request pending; refresh/login retains read state; acceptance notifies only B.
- Meal transitions notify correct recipients once; retry/rollback never duplicates or changes streak incorrectly.
- Memory only for authorized counterpart; unloaded pages stay unread; same-ID dots synchronize; off-page targets open.
- Concurrent mark-all/new arrival leaves new event unread; pagination avoids loss/duplicates; account-switch in-flight requests cannot leak data.
- Block/unfriend/deletion consistently affect list/summary, no private payload leaks or unresolvable dots; honest retry.
- Foreground-only/no overlapping polling, resume refresh, no history banner replay; two sessions and event bursts.
- Mobile tabs/desktop sidebar, large fonts/screen reader/keyboard/reduced motion; do not rely on color; physical-device checks separately.

Run Python unit/API/privacy/transaction/migration + Ruff; client tests/typecheck/lint/web export; three-account browser and native manual checks. Use reviewed scope base, not HEAD to hide changes. Runtime checks were not run in the original documentation task.

## Choices originally awaiting decision

1. In-app/dots first (recommended) versus immediate closed-app push.
2. Friend/Follow unread first versus simultaneous new Friends/Following feed cursors.
3. Exact-content/tap acknowledgement versus all-explicit manual marking; never auto-read all on tab visit.
4. Event/lifecycle matrix, dot/count bell, importing pending requests, retention.

These were not AGREED at original planning time. Current selected behavior is in the V2 contract; do not reopen already answered questions or treat unresolved retention as decided.
