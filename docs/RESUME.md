# Resume NTHU BITE

> Historical/checkpoint material below may describe older source or environments.
> Current setup: [RUNNING.md](RUNNING.md). Current implementation and acceptance:
> [documentation map](README.md#current-work-and-acceptance). Do not treat older
> schema versions, test counts or missing-dependency diagnoses as current facts.

## Latest task — AUTH-USERNAME, 2026-10-11

Direct leader request replaces email/display-name forms with username/password.
See [AUTH-USERNAME handoff](handoffs/AUTH-USERNAME.md). Source/API/Profile now
use username; existing email-based users can log in using their old email as
username. Database schema remains 0005, with the existing identifier column
mapped to username; no original DB migration/reset occurred.

The current local backend runs against the preserved snapshot recorded in
`.local/runtime-local-server/runtime.json`; Expo remains on8081 and API on8000.
Use the snapshot restart procedure in the handoff, not the standard launcher,
while the original DB stays0004. Prior Food/Social/integration work remains dirty
and pending review; this Auth task does not complete combined release acceptance.

## Latest checkpoint — INTEGRATION-CYCLE-001, 2026-10-11

Read [current project status](archive/reports/PROJECT_STATUS_2026-10-11.md) before historical
sections below. Both Food and Lead branches remain at c9ceeb9 with dirty work
preserved. Lead Auth health0004→0005 correction was explicitly approved and passes
21 final browser groups; final Social regression11 passes. Saved DB remains0004
and requires a separately authorized upgrade. No merge/push/live-data write.

Independent Food combination/race/invalid-price QA passes. Seven critical journeys
passed on the earlier export; repeat them on final `ic-auth-56331565`, then on a
reviewed combined candidate. Food M2A owner handoff/tests and final acceptance,
combined integration, physical/native/LAN rehearsal and product decisions remain
pending. AGY quota unavailable; do not repeatedly retry. Detailed Lead handoff is
`.local/worktrees/lead-social/docs/handoffs/INTEGRATION-CYCLE-001.md`.

QA listeners8765..8768 were absent at checkpoint. Historical PID/service and
browser-blocker statements below are not current process inventories or permission
to stop/migrate anything. Preserve existing source, untracked files and test artifacts.

## Latest task — FRIENDS-SOCIAL, 2026-10-11

Read [feature contract](features/FRIENDS-SOCIAL.md),
[handoff](handoffs/FRIENDS-SOCIAL.md) and
[product analysis](PRODUCT_STRATEGY.md). Leader approved mutual code/QR Friend,
accept/unfriend/block; independent one-way Follow; Private/Friends/Community;
Community = all BITE sign-ins without NTHU verification; Together/Shared Memories
require current Friend. These supersede earlier own-only Social/album-read policy.

Source requires revision 0005. Current port 8000 backend remains 0004, PID13592
when inspected; Windows denied stopping it even with escalation. Do not migrate
the saved database underneath it. Stop the verified old backend, then run the
launcher (backup/row verification now precedes migration). New UI browser gate
is unverified: local JS blocked by ERR_NETWORK_ACCESS_DENIED. Do not reuse older
visual screenshots as new feature evidence. Physical QA, moderation/distribution,
Locket widgets and Wrapped remain incomplete. Preserve existing branch/work.

## Latest visual task - UI-INSTAGRAM, 2026-10-11

The user's no-green/Instagram request supersedes the earlier pastel appearance.
Read [the current design contract](features/UI-INSTAGRAM.md) and
[handoff](handoffs/UI-INSTAGRAM.md). This visual slice is ready for review, with
same routes/API/schema and private media. Single-account Edge review passed;
expanded multi-account acceptance is still unverified due to network denial.
No Python product suite or physical-device verification was run for this slice.
Earlier daily nutrition/plan retention/partner avatar decisions stay OPEN.
Keep all existing staged/unstaged work and do not push, merge or mark Issue Done.

## Latest implementation — UI-REFRESH, 2026-10-11

After updating requirements, the leader requested implementation and apple-design.
New white/pastel layouts and own-account avatar are implemented; saved daily
plans, nutrient source/fixtures, approved food imagery and wider avatar readers
await the still-pending product questions. Read
[the implementation contract](features/UI-REFRESH-IMPLEMENTATION.md) and
[handoff](handoffs/UI-REFRESH.md) before resuming. Do not infer answers from elapsed
time, a preselected UI option or the approval of sandbox test commands.

API/local DB are now revision 0004. The DB was backed up and all original rows
were preserved. Profile.avatar_path and own-avatar endpoints are additive;
current importer still rejects nutrition/image fields. Updated launcher/login/
test-account tooling require 0004. No new dependency or cloud service.
Keep current staged/unstaged work. No push, merge or Issue Done action.

## Prior instruction — requirements refresh, 2026-10-11

The project leader requested documentation changes for a white/pastel interface,
screen references, Profile avatar and Planner nutrition for a selected daily plan.
Read root DESIGN_SYSTEM.md/PRODUCT_SCOPE.md/DECISIONS.md,
[UI-REFRESH.md](features/UI-REFRESH.md) and
[requirements handoff](handoffs/UI-REQUIREMENTS-2026-10-11.md) before coding.
Only documentation changed in that task. Avatar/daily-plan/nutrition contracts
and reader/source decisions need impact review; new implementation is not claimed.
Preserve all pre-existing staged/unstaged work and prior checkpoint evidence.

## Prior implementation task

Previous task: MVP-COMPLETION, directly assigned by the user on feature/mvp-completion.
Read AGENTS.md, root DECISIONS.md/ARCHITECTURE.md/PRODUCT_SCOPE.md/DESIGN_SYSTEM.md,
docs/PROGRESS.md, git history: docs/checkpoints/MVP-COMPLETION.json and
docs/handoffs/MVP-COMPLETION.md. Root planning files are at the repository root;
old docs/DECISIONS.md and docs/ARCHITECTURE.md references are stale.

## Current implementation

Auth, catalog, Python planner, private own-post Social, pair invitation/accept/
cancel/mutual confirmation, GPS comparison/manual fallback, pair streak/recovery
and append-only shared photo memories are implemented and connected to Expo.
The client uses approved pastel tokens, icons, visible focus/error states,
collapsible Discover filters, dish-linked posting and Profile navigation links.
Web sessions remain memory-only. Together refreshes every 15 seconds while focused.

The 2026-10-10 approvals already recorded in root DECISIONS.md and
docs/features/MVP-COMPLETION.md supersede older pending palette/demo/lifecycle/
GPS/recovery records. Broad Social sharing/moderation and memory editing/deletion
remain OPEN. Do not widen that scope.

## Local state

Saved backend/data/bite.db was backed up under ignored .local/backups, migrated
from 0001 to 0003, and received the explicitly approved synthetic demo catalog:
2 [DEMO] venues, 8 [DEMO] dishes. All pre-existing user/session rows were preserved.
See docs/checkpoints/mvp-local-database.json. Never delete this DB to fix a check.
The previously exposed HEAD test password is already invalid; current ignored
credentials were preserved. No tokens/passwords belong in repository docs.
The staged removal of .local/test-account.json must remain intact.

## Verification and limitations

See docs/VERIFICATION.md and the checkpoint journals for actual outcomes.
Backend dependencies now exist; older dependency-blocked reports are historical.
Core rendered workflows passed against disposable real FastAPI/SQLite using Edge.
Later expanded browser attempts experienced sandbox ERR_NETWORK_ACCESS_DENIED;
Windows asyncio socket creation also failed intermittently, then passed on rerun.
Never hide these failed attempts or infer that physical-device UI was tested.

Native GPS lacks an installed expo-location adapter. Web requests foreground GPS;
native and denied/unavailable GPS use the explicitly labeled manual fallback.
Native location access, real phone/safe-area/keyboard/media/SecureStore checks,
release performance and screen-reader testing remain outstanding.
Do not retry unchanged registry downloads or bypass sandbox security controls.

## Continue safely

1. Preserve all staged/unstaged work and remain on feature/mvp-completion.
2. Read the latest checkpoint/handoff before changing source.
3. Run backend tests, client checks and real HTTP smoke as documented in RUNNING.md.
4. Run the expanded browser gate when local socket/browser access works.
5. Install the SDK-matched expo-location dependency from a normal terminal only
   when package access is available, then implement/test native foreground GPS.
6. Record new evidence in a small checkpoint; keep historical journals.
7. No automatic push, merge, force push, deployment or Issue Done claim.
