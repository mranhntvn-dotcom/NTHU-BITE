# Accounts and Together implementation report

Date: 2026-10-18. Direct assignment: **SHARED-ACCOUNTS-TOGETHER**.
Branch: `feature/accounts-together-reform`. No GitHub Issue was supplied.
The leader explicitly authorized cross-owner API, privacy, schema and client changes.
No push, merge, deployment, paid service, API key, database reset or destructive
migration was performed. Existing account drafts and unrelated project-progress
notes present at startup were retained. No production waiting accounts were seeded.

## Implemented behavior

- Directed public follows/private follow requests; accept, decline, cancel,
  unfollow and remove-follower act on the correct direction. Friends derive
  exclusively from two active follows. Counts derive from current active rows.
- Username prefix search and existing personal code/QR entry. State labels are
  Follow, Requested, Following, Follow back and Friends. Code entry creates at
  most one directed follow, never a separate friendship.
- Public/private setting with explicit pending-approval acknowledgement on
  public conversion. Current followers survive private conversion. Social feed,
  post detail, comments and image reads enforce account and post privacy on the
  server. Matching photos use a separate authenticated private-media endpoint.
- Persistent directed End connection & hide. Close direct chats/matches, release
  slots, remove both follows and pending requests, cancel future shared meals,
  end the pair streak, leave shared groups and transfer ownership consistently.
  Restricted history is unavailable/redacted; discovery remains possible only
  for the restriction owner through the minimal deliberate-search shell.
- Owner-initiated reconnection with limited recipient invitation, accept/decline/
  cancel, deduplication and cooldown. Acceptance rechecks independent restrictions
  and hard blocks and grants mutual follows through explicit consent. It does
  not reopen a closed DM or restore the ended pair streak.
- Saved adult matching setup: catalog multi-select/search, real food tags,
  separate dietary requirements, age/birth-date support, self-described gender,
  private preferred gender/age range, optional selected photo and short bio.
  No academic major, faculty, hometown or year-of-study field was added.
- Opt-in 30-minute matching queue, cancel/expiry/empty states, mutual mandatory
  age/gender filters, no self/friend/blocked/restricted/occupied-slot matches.
  Weighted normalized Jaccard ranks canonical IDs and dish taxonomy; exact dish
  and shop overlap outweigh broad tags/canteens. Redundant broad signals are
  discounted; only scores within 0.02 of the best use random tie-breaking.
  There is no candidate browser, swipe, group matching or compatibility percent.
- Atomic SQLite matching creates one connection, conversation, two memberships,
  two unique user slots and notifications. Mutual approved follows promote the
  existing match to friends and release slots while retaining the same chat.
- Authenticated REST chat with 4-second foreground polling, cursor pagination,
  message ordering, unread watermarks, text/emoji and canonical dish/shop cards.
  Send retries retain a client key. Sender identity is session-derived; membership
  and current relationship access are checked on read, history and send.
- Bibi has complete code-native cream bun/green leaf artwork, wave/curious/
  thinking/happy/eating poses, accessibility labels and no motion to conflict
  with reduced-motion settings. The composer dock is separate from prompt
  sheets so it stays keyboard-safe. Suggestions can be closed/disabled/recalled.
  Twelve local templates span ice/play/meal with metadata and recent-repeat
  avoidance. Secret answers remain server-side until all participants answer;
  groups answer in turns. Skip/cancel/expiry never gates chat or meal invitations.
- Versioned meal invitations include canonical canteen/shop/optional dish,
  timestamp/timezone and note. Each person RSVPs separately. A counterproposal
  preserves the agreed predecessor until consent to the changed plan; it does
  not overwrite its time/place. Attendance is self-confirmed after the start.
- Optional group names (default Meal buddies) and selected/cropped private group photos.
  Group photo reads require membership and independently check restrictions against
  the original uploader, including after ownership transfer.
- Friends-only group invitations with explicit acceptance, current-friend and
  all-member restriction revalidation, owner/admin roles, transfer/removal/leave,
  invitation management, group chat, Bibi, meal RSVP and group streak records.
- Existing GPS/camera/dorm-test Together history, photos, verification provenance,
  streak and recovery remain. New and legacy meal credit share the original
  policy: max 3 points per Taiwan day, >=3h spacing, 72h continuity, 48h recovery
  grace and 2 recoveries per month. A ledger records successful AND denied
  attempts so retries cannot turn an ineligible meal into another point.
  Only actual confirming attendees receive pair/group event attribution; new
  members cannot confirm old invitation snapshots or inherit attendance.
- Profile privacy updates keep the session authenticated and preserve the current
  route. Notification reads revalidate access; cross-conversation SQL correlation
  is explicit, and reconnection exposes only the limited decision invitation.

## Files and contracts

Auth/Social models and `social/interface.py` are the account policy source;
`social/connections.py` implements directed transitions. Social reads continue
through the existing post/media routes. Together's `community_models.py`,
`community_schemas.py`, `matching.py`, `community.py`, `meals.py` and `interface.py`
add the new behavior alongside the preserved `router.py` GPS/camera workflow.
Food exposes catalog/taxonomy through its existing module interface.

The client retains its API/session provider and five tabs. `api/together.ts`
defines typed contracts; the compatible API client adds new methods. New chat,
TogetherHub, MatchingSetup, MealPlanner and Bibi components reuse existing UI,
private photos, image cropper, venue picker and safe-area patterns.
`ConnectionsPanel` and Profile now use the canonical directed-follow model.

`docs/API.md`, `docs/SCHEMA.md`, `docs/openapi.json`, `DECISIONS.md`,
`ARCHITECTURE.md` and the task contract describe the superseding behavior.
Local launcher/importer/test-account schema checks now recognize revision 0010.

## Migration and run commands

From the repository root, with the existing environment installed:

```powershell
# Recommended: recognized revision check, private SQLite backup and row preservation.
Push-Location backend
& ./.venv/Scripts/python.exe ../scripts/migrate_local.py
# For a fresh isolated database, Alembic alone is also supported:
# & ./.venv/Scripts/python.exe -m alembic upgrade head
Pop-Location
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
```

Migration 0008 retains accepted legacy friendships as history and maps each
accepted pair to two active follows unless hard-blocked. Pending legacy requests
map only to pending requester-to-recipient follows; existing one-way follows
remain one-way. No pending row becomes approved during migration. Existing post
audiences, stable IDs, sessions, hard blocks, streak rows and recovery events
remain. 0009 adds the new tables/constraints/indexes and status-validation
triggers without rebuilding the follows table. Migration 0010 adds uploader-attributed private group photos; all three new revisions refuse downgrade.

The actual local database was backed up to private `.local/backups/` and upgraded
successfully to 0010. Original-row/column preservation, SQLite integrity and
foreign keys passed. Running the migration again was a no-op. No real user data,
backup, credentials or media were added to source control.

## Validation evidence

- Backend full suite: **172 passed** in the final combined sequential run
  (one upstream Starlette/AnyIO deprecation warning).
- Client Node tests: **47 passed**, including privacy/session race handling,
  authenticated media, transport, account directions and request retry keys.
- TypeScript typecheck: passed. ESLint: passed. Ruff: passed.
- Web export: passed using `node e2e/export-test.mjs`; no service/key dependency.
- Launcher/test-account/scope utility tests: **23 passed, 1 skipped**. The skip
  is the existing missing-dependency startup case because dependencies are installed.
- Real localhost Uvicorn startup smoke: passed auth, session revocation, catalog,
  Planner, profile, test-account create/reuse on a disposable database.
- Fresh and populated migration tests cover original account/catalog/history,
  directed conversion, pending preservation, blocks, streak and foreign keys.
- Edge browser: **6 new end-to-end flows passed, zero JavaScript errors**, including
  the final optional group-photo picker/crop/upload. **11 existing V2 browser
  checks passed**, including Social camera/crop, polls, likes/comments, venue GPS,
  paired photos, streak, avatar and persistent notification read state.
- One parallel backend run had 168 passes and 3 Windows event-loop socket setup
  errors (`WinError 10013`, before endpoint assertions). The affected account
  tests passed separately, and the subsequent sequential full run passed all
  171 tests, followed by **172 passed** after the final legacy-email regression.
  No permission check or assertion was removed to mask the failure.
- `git diff --check`: passed. Scope check: failed, as described below.

Reproduction commands:

```powershell
& ./backend/.venv/Scripts/python.exe -m pytest backend/tests -q
& ./backend/.venv/Scripts/python.exe -m ruff check backend scripts
& ./backend/.venv/Scripts/python.exe -m pytest scripts/test_run_local.py scripts/test_test_account.py scripts/test_check_scope.py -q
& ./backend/.venv/Scripts/python.exe scripts/startup_smoke.py
& ./backend/.venv/Scripts/python.exe scripts/export_openapi.py
Push-Location apps/client
npm.cmd test
npm.cmd run typecheck
npm.cmd run lint
node e2e/export-test.mjs
node e2e/accounts-together.mjs
$env:BITE_WEB_TRANSPORT = 'in-process'
node e2e/social-v2.mjs
Pop-Location
```

The browser bridge uses real FastAPI and disposable SQLite/media through stdio;
it verifies compiled UI/API integration, not TCP/CORS. TCP startup has its own
smoke test above. Browser screenshots/results live in ignored `.cache/`.

## Assumptions and precise limits

- Matching is adult-only (18-100). Age is computed from a saved birth date in
  Taiwan time, otherwise explicitly self-reported. Matching photos are optional
  so a sparse local catalog never blocks setup; at least one food preference is
  required. Gender criteria use normalized self-described values and Any.
- Queue expiry is 30 minutes. Group invitations expire after 7 days; Bibi after
  24 hours. Reconnection has a 24-hour retry cooldown after decline/cancel;
  group reinvitation has a one-hour cooldown. Duplicate pending actions are idempotent.
- The current catalog has dish-to-canteen and dish-tag data, but no canonical
  dish-to-shop mapping. Scoring never invents that relation or food photography.
  Current local data has canteens but no dishes, so canteen-only setup is supported.
- New meal attendance is self-attestation within 24 hours after scheduled start,
  not GPS/allergy/identity verification. It does not relabel historical V2 proof.
  Both people must request recovery for a new pair meal; group recovery requires
  all confirming attendees' consent. Legacy recovery behavior is unchanged.
- Initial group meal confirmation requires at least two accepted participants;
  a changed group proposal requires all its snapshot participants to reconfirm.
  Pair credit requires both confirmations; group event credit is once per event,
  with exact attendee attribution. Late confirming original invitees can be
  attributed without adding another group point. Leave/rejoin cannot backdate
  attendance. Ownership succession is admins first, then earliest join, stable ID
  as tie-break; empty groups archive.
- Meal cards are planned in chat alongside the existing Planner food-budget flow;
  they do not silently overwrite a personal daily nutrition plan.
- App meal entry uses Asia/Taipei. Asia/Taipei and UTC work on Windows without
  an OS timezone database; other IANA zones depend on platform zone data.
- Closed DM histories remain closed after reconnection. Existing historical
  legacy meal records retain their original current-friend album policy after
  restrictions are gone; ended pair streak counters are never restored.
- Bibi uses accessible static poses, not a multi-frame animation. Suggestions
  and disclosure controls are local to the current screen session.
- Real iOS/Android hardware, keyboard/safe-area behavior, camera permissions,
  location hardware and native binary builds were **not run**. Web emulation
  cannot replace those checks. No public deployment or external-load testing
  is claimed. Already-read or saved information cannot be revoked; this does not
  promise protection against unrelated new accounts.

## Scope/review status

`check_scope.py --owner social --base origin/main` was run and failed as expected
for this explicitly cross-owner task and the pre-existing branch divergence
(4,044 changed paths in the final check relative to the old main baseline). No ownership policy,
approval exemption or misleading base was introduced. The original task approval
covers the account, Food interface/import compatibility, Together and shared
changes; human cross-owner review is still required before merge.

No native acceptance or merge approval is claimed. See the per-task handoff and
prepared PR description. Unrelated project-progress notes remain untouched.


Legacy login emails are not public usernames: people/search responses never
expose an email-shaped legacy identifier. Those accounts retain login and
code/QR connections. Legacy meal lookup by email or known user ID returns the
same neutral unavailable response for a restricted pair as for an unknown account.


## Final validation entry

The final source passes 172 backend tests, 47 client tests, TypeScript typecheck,
ESLint, Ruff, web export and Git whitespace checks. The 6 new browser workflows
and 11 existing Social/Together V2 browser checks passed with no JavaScript page
errors. Private group-photo selection/crop/upload was included in the final new
browser run. Chat/Bibi and group screenshots were visually inspected. The real
TCP startup smoke and 23 launcher/utility tests passed (one expected skip).
The migrated local database is at 0010 with successful integrity/FK checks,
private pre-upgrade backups and a confirmed no-op repeat upgrade.

The assigned main journeys are implemented and automatically integrated. Remaining
acceptance work is real native-device QA and human cross-owner review. The scope
gate failure and transient Windows socket setup error are reported above, not
suppressed. No push, merge, deployment or user-data reset was performed.

## Local login follow-up - 2026-10-18

The live login screen still required health revision 0007 after the API had
migrated to 0010. This displayed the local-service-unavailable warning even when
the page, JavaScript bundle and API returned HTTP 200. Updated the login gate to
0010; incompatible revisions remain rejected. Earlier server-only availability
checks did not cover this UI condition.

Added `apps/client/e2e/service-health.mjs`. Against the real running Expo/API,
it reproduced the warning before the fix and passed after the fix. It checks
the live backend revision, rejection of an unsupported revision, recovery via
Retry, and a simulated connection failure followed by recovery. The optional
`--verify-login` mode uses the existing private local test-account credentials
without printing them or creating/resetting an account; login, Profile and
logout also passed. Network-failure/revision cases intercept only the health
response in the isolated browser context. Evidence is under the ignored
`.cache/service-health-web/` directory.

Commands run from `apps/client`: `node e2e/service-health.mjs --verify-login`
(5 checks passed, no page errors), `npm run typecheck`, `npm run lint`, and
`npm test` (47 passed). `git diff --check` passed. Backend tests were not rerun
for this client-only fix; no backend, database or API contract changed.

## Local demo data and 5 MB image follow-up - 2026-10-18

The leader requested diverse local demo accounts/public food posts using the
supplied portrait folder and permitted online food photography, then raised image
uploads to 5 MB without the 16 MP application ceiling. This work is additive;
there is no migration, reset, deployment, remote account or paid API dependency.

Implemented a shared 5,000,000-byte image policy across avatars, matching/group
photos, Social and Together. JSON/base64 requests allow 7,000,000 bytes and
6,666,668 base64 characters, with decoded bytes rechecked exactly on the server.
Client crop uploads retain resolution and start at JPEG quality 95 rather than
forcing 1024 px. Storage retains original/cropped resolution within the byte
budget, trying JPEG qualities 95/92/88/84 and proportional reduction only when
necessary; the former fixed 1600 px ceiling is gone. Metadata stripping, private
media authentication, type validation and Pillow bomb protection are unchanged.
OpenAPI and the current API documentation reflect the new bounds.

`scripts/seed_matching_demo.py` explicitly seeds this clone only with `--apply`.
It made a private pre-seed backup, created nine clearly labeled fictional demo
accounts with saved matching cards/preferences, and added 18 public imported
food posts, six illustrative dishes and two demo venues/shops. Six downloaded
food images are credited in captions and `docs/data/demo-food-images.json` under
the Unsplash License. Wikimedia downloads returned HTTP 429, so no repeated
download loop was used; free Unsplash files were downloaded successfully instead.
No supplied portraits were uploaded to an external service or modified in place.
Fictional ages/genders do not describe the pictured person.

The seed uses stable post IDs and verifies account credentials/catalog ownership
before reuse. Running it twice left exactly nine demo accounts and 18 demo posts.
All original user rows matched the pre-seed backup; database integrity and foreign
keys passed. The local database has 12 users total, including the nine new demo
personas. Prepared demo profile edits are preserved on rerun. Imported photos use
the existing legacy/imported-post representation, with explicit sample/source
copy; no camera ticket, fresh-capture evidence, attendance or streak was invented.

The background local demo queue helper keeps one demo persona actively searching
at a time, respects normal 30-minute expiry and all match eligibility rules,
and avoids exhausting the pool through demo-to-demo pairing. It never queues
`demo_taster` automatically and never creates follows. At final verification
`demo_linh` was searching, with zero active demo match slots, ready for the user.
The helper's actual PID is in `.cache/run/matching-demo-queue.pid`; logs are in
`.cache/run/demo-queue.*.log`. Stop that process to stop re-enqueuing.

Run instructions: [docs/LOCAL_MATCHING_DEMO.md](../../LOCAL_MATCHING_DEMO.md).
Private account/password instructions are in `.local/DEMO_ACCOUNTS.md`; the
reusable manifest is `.local/matching-demo.json`. Neither is committed or logged.
The app is running at http://localhost:8081, with the API healthy at schema 0010.

Actual validation:

- Full backend: **174 passed**, one upstream deprecation warning. The first run
  found the old 3 MB body-limit regression expectation; it was updated to assert
  the new request ceiling with the same 413/cache/CORS assertions, and the full
  rerun passed. New tests cover exact 5 MB acceptance/overflow, >16 MP resolution
  retention, metadata removal and bounded stored output. Windows tests used an
  IPv6 internal asyncio socket pair to avoid this environment's IPv4 denial.
- Frontend typecheck, lint and `npm run export:web -- --output-dir artifacts/demo-web`
  passed. `npm test`: **47 passed, 1 environment failure**; the existing real
  localhost HTTP test cannot bind an IPv4 ephemeral port (`listen EACCES`). A
  second attempt confirmed the same restriction. No test was deleted or skipped;
  the new decoded-byte boundary test passed.
- Scoped Ruff over app code, changed tests and the new seed helper passed.
  Repository-wide scripts Ruff also reported existing E501 lines in
  `rotate_test_credentials.py:58`, `startup_smoke.py:116`, and `verify_local.py:27`;
  those unrelated lines were left unchanged. Git whitespace checks passed.
- Live browser: demo login, all 18 public food photos, saved matching settings,
  sharing-consent gate and real supplied >16 MP picker/crop/upload passed with
  no JavaScript page errors. The first image-count check ran before all 18 images
  finished loading; retaining the exact count and allowing 20 seconds passed.
- On an isolated SQLite **and media** copy, normal queue matching, real common
  preferences, matching-card photo access, no automatic friendship, authenticated
  public photos, idempotent chat send, and a real >16 MP/>2 MB portrait retaining
  its original dimensions all passed. This did not consume the user's match slot.
  Evidence: `.cache/demo-review/{seed-report,browser-report}.json` and screenshots.

Native hardware QA was not run. Demo accounts require another signed-in browser
to reply; they are not automated chat bots. Original production matching and
camera-only posting behavior remain in force.

The follow-up scope check (`--owner social --base origin/main`) returned 1 for
the explicitly cross-owner changes and pre-existing baseline divergence. The
full output is `.cache/local-demo-scope.txt`; neither policy nor base was altered.

## Other users' avatar visibility follow-up - 2026-10-18

The leader reported that other people's avatars were invisible. Auth restricted
the binary image reader to the owner, while Social/people did not provide a
viewer-authorized avatar path and the UI supplied paths only for the current
user. Fixed both metadata and binary authorization, without a migration or new
dependencies. Added `visible_avatar_path` to Auth's module interface; it uses
Social's existing profile policy as the shared source of truth.

Signed-in viewers can now see public-profile avatars and private avatars when
they have an approved active follow. Either direction of hard block/restriction
denies reads and filters avatar paths from response metadata, including minimal
reconnection shells. A cached/known URL does not bypass permission changes.
Pending follow/reconnect requests, matching and group membership alone do not
grant private avatar access. Separately consented matching-card photos keep
their existing policy. Avatar upload/replacement/removal remains owner-only.

People/search/follow lists and conversation members now return nullable
`avatar_path`; posts/comments return nullable `author_avatar_path`. Updated the
client types and reused BiteAvatar in Social authors/comments, Connections,
Together direct conversation lists/headers and member lists. Missing/unauthorized
photos use initials. Updated decisions, API/schema docs and generated OpenAPI.
Handoff and PR description: `docs/handoffs/SOCIAL-AVATAR-READERS.md`.

Actual checks:

- Targeted avatar tests: **14 passed**, including public readers without mutation
  rights, private pending/approved/unfollow transitions, metadata filtering,
  hard blocks/hides in either direction, pending reconnect restrictions, stale
  versions/removal and separation from matching-card photos.
- Full backend regression: **182 passed**, one upstream deprecation warning.
  Used the existing local IPv6 internal socket-pair workaround for Windows.
- Client: **48 passed**, with no skipped/deleted tests or transport overrides.
  The earlier IPv4 socket restriction did not recur in this run. Typecheck,
  ESLint and `npm run export:web -- --output-dir artifacts/avatar-web` passed.
- Scoped Ruff and Git whitespace checks passed. The required scope gate returned
  1 for authorized cross-owner work and existing origin/main divergence; output
  is `.cache/avatar-readers-scope.txt`, with no base or policy alteration.
- Real browser `node e2e/avatars.mjs`: **3 checks passed**, no page errors.
  Verified another author's actual image in Community and Add your friend,
  plus authenticated bearer transport with no token URLs. Screenshot visually
  inspected; evidence is `.cache/avatar-readers-web/`. This check created/revoked
  only its own demo login session and did not change relationships or match slots.

Restarted the local backend to serve the fix; Expo remains running at
http://localhost:8081. Native hardware QA was not run. No user data reset, push,
merge or deployment was performed.

## View other users' Bio pages - 2026-10-18

Added an authenticated `/person?id=<stable user ID>` screen showing another
person's name, public handle, permitted avatar/bio, privacy and connection state.
The existing Person endpoint already authorizes these fields; no backend
production code, API/schema migration or dependency changed. Private unapproved
viewers and restriction owners get minimal shells, while forbidden/unknown
targets have a neutral unavailable/error state. Bio is rendered only when
`can_view_content` permits, with an explicit empty state for an unset bio.

Added a reusable accessible ProfileLink to names/avatars in Social posts,
comments, Connections, direct chat headers and member lists. Parent modals close
before opening the profile. Own identities open the existing editable Profile.
The page's Manage connection sheet reuses ConnectionsPanel and refreshes profile
data on dismissal; focus, app resume and manual refresh also revalidate. This
does not introduce automatic follows, DM rights, profile counters or access to
private Social posts. The five tabs remain unchanged.

Checks performed for this follow-up:

- Relevant backend reform/API tests: **19 passed**, including the new real
  nonempty-bio regression through public/private/pending/approved/unfollow/hide
  states. Scoped Ruff passed. The full backend suite was not rerun for this
  frontend feature; the previous 182-test full run is recorded separately above.
- Client unit tests: **48 passed**. Typecheck and ESLint passed; Expo web export
  was run to `apps/client/artifacts/person-web`. Git whitespace checks passed.
- `node e2e/person-profile.mjs`: **5 checks passed**, no page errors. Real Social
  author and search-result navigation, parent-modal closure, permitted bio/avatar,
  own-profile navigation, plus browser-isolated private/404 response states and
  Retry. Private server authorization is covered separately by the API regression.
- `node e2e/avatars.mjs`: **3 checks passed**, confirming author/search avatars
  and authenticated transport still work after identity links were added.
  The modal assertion now scopes to the actual dialog rather than a background
  card. Evidence/screenshots: `.cache/person-profile-web/` and
  `.cache/avatar-readers-web/`; the public Bio screenshot was visually inspected.
- The required social scope gate returned 1 for the approved cross-owner work
  and existing origin/main divergence. Output: `.cache/person-profile-scope.txt`.
  No base or ownership policy changed. No push/merge/deployment was performed.

During browser verification, an initial test incorrectly expected a full reload
to preserve this app's intentionally memory-only web session; corrected it to
exercise in-app refresh without changing authentication behavior. A second test
initially selected an occluded background author instead of the modal result;
scoping to the real dialog resolved it without forced clicks or relaxed checks.
The user data and matching slots were not changed by these read-only checks.
Native hardware QA was not run. See `docs/handoffs/SOCIAL-PROFILE-BIO.md`.

## Account and Together refinement completed locally - 2026-10-18

The leader requests prioritizing completion of existing Together and Account
features. The settings/Passport/stories, match reveal, Bibi Secret Menu, Meal
Tickets and Our Table slice now has completed local integration evidence. See
[the completion handoff](../../handoffs/ACCOUNT-TOGETHER-POLISH.md) for the exact
changed files, commands, failed attempts, shared impact and remaining acceptance.

User-visible corrections:

- Passport users can remove favorites/shops that no longer exist in the catalog.
- Chat retains its draft and content through temporary transport errors; current
  authorization denial clears private state/dialogs. Read-receipt failure does
  not discard a successfully loaded chat. Introduction/Bibi failures show inside
  their active sheet rather than behind it.
- Meal entry rejects impossible Taiwan calendar dates and past times; RSVP,
  revision and 24-hour attendance guidance match server eligibility. Submissions
  lock their selectors. Attendance stays self-attested and never claims GPS proof.
- Ticket sharing can be refreshed, and an empty older page keeps navigation to
  newer tickets. Other-person Passport/ticket state resets for a different person.
- Our Table stops exposing editing when current role no longer permits it.
  Together queue/list polling retains data instead of flashing empty controls.
- Selectable shared buttons expose their pressed state on web while preserving
  native accessibility and existing visuals; ordinary actions remain unchanged.

Server corrections reject coercible/oversized Passport and meal IDs before SQLite,
record match introduction receipts only for actual active matches, cancel every
old active Bibi prompt even during same-second starts, and reserve Secret Menu for
explicit selection. Generic Play no longer randomly rejects text answers by
requiring a dish. Streak, recovery, friendship and privacy rules are preserved.

The existing additive 0011 schema now has synchronized API/schema documentation
and generated OpenAPI: **95 paths**, including the previously missing 12. No new
dependency, schema revision or saved-data migration was introduced here.

Final local checks:

- **203 backend tests passed**; one upstream Starlette/AnyIO deprecation warning.
- **51 client tests passed**, zero skipped; TypeScript, ESLint, Ruff and web export passed.
- **8 new rendered workflow groups passed** with three disposable accounts:
  settings/privacy, Passport audiences, explicit story sharing, Secret Menu and
  meal handoff, real UI attendance/Ticket consent/withdrawal, Our Table/member
  voting/selected-dish handoff, chat outage/revocation and 320/390/1280px layout.
- **6 existing matching/group flows** and **11 Social/Together V2 checks passed**;
  all recorded browser runs have zero uncaught page errors. V2 camera/GPS are simulated.
- The compiled UI uses the existing stdio bridge to real disposable FastAPI/SQLite.
  A deliberate transport abort tests an outage; permission loss uses a real server
  restriction. No successful API result is fabricated.
- Separate **real TCP startup/auth/account reuse/catalog/planner/profile/revocation
  smoke passed**. Script utility suite: **30 passed, 1 expected skip**.
- Screenshots of settings, Secret Menu, tickets and Our Table were visually inspected.
  New evidence: `.cache/account-together-polish-web/result.json`; existing matching
  evidence: `.cache/accounts-together-web/`; V2: `.cache/account-together-polish-v2/`.

Intermediate failures remain documented: Windows socketpair setup restrictions,
the real random Secret Menu regression, fixture-selection instability, ambiguous
test selectors/expected 204 response, and pending polls during test fixture shutdown.
The production regression and test lifecycle/fixture issues were corrected;
no assertions were removed to obtain passing checks.

Full rendered HTTP/CORS acceptance remains unverified: the normal and escalated
HTTP browser attempts encountered ERR_NETWORK_ACCESS_DENIED. Browser stdio
evidence and separate TCP smoke do not replace that gate. Physical iOS/Android,
SecureStore restart/permissions, keyboard/safe areas, native release and on-site
GPS QA remain unrun. Human cross-owner review is required before integration;
scope gates against the old main still report broad existing divergence.

Restarted only the verified local backend helper to load the corrections. Its
health is **ok / 0011 / test**, served OpenAPI has 95 paths and the new reference
bound, and Expo remains running. Existing accounts, relationships, media and DB
were preserved. No push, merge, public deployment or production fake-user seeding.
