# Social, notifications and Together V2 — implementation contract

Direct assignment, 2026-10-15. The leader explicitly requested full implementation
of the preceding plans, allowed poll vote changes, locked canteen changes after
the first GPS confirmation, supplied three campus venues, then requested temporary
GPS-free dorm testing. This dated contract supersedes unresolved implementation
proposals in the two `*-PLAN.md` documents. No GitHub Issue was supplied.

## Social and avatar

Avatar selection opens a circular crop preview with pan, pinch, zoom buttons,
rotate and reset. Save performs an actual image crop. Avatar readers remain
owner-only. Existing avatars/posts are preserved.

New posts require a purpose and 1–1000 nonblank caption characters. A meal blog
requires one camera photo; a question supports text alone or one camera photo.
New post photos are cropped to 4:5. Polls have 2–4 distinct options of 1–100
characters, no photo, and one vote per reader. Readers can change their vote;
aggregate counts/percentages appear only after voting. Voter identities are not
returned. Likes are idempotent set/unset. Comments are flat, paginated, 1–1000
nonblank characters; authors can delete their own comments. No unapproved
moderator, comment editing, reply or reporting policy is introduced.

Canteen/shop links are optional and must match. Audience defaults to Private;
Friends and Community retain existing authenticated access/block rules. Community
is not anonymous/public Internet access. Legacy images retain original framing
and are not relabeled as freshly captured.

Camera capture uses `expo-camera`, then a server-issued ten-minute ticket bound
to user/purpose/session. Tickets permit idempotent retries, not cross-user/session
reuse. Camera selection has no gallery/file upload control. These checks enforce
the ordinary app workflow; neither client photos nor GPS are cryptographic proof
against a modified client. The API still validates and sanitizes every image.

## Together

1. Choose an accepted friend and configured canteen; send invitation; recipient
   accepts. At most one active invitation per pair.
2. In GPS mode each participant confirms arrival inside the selected building's
   snapshotted radius, accuracy <=50m. Their transient samples must be <=120s old
   and within 100m of one another. Failed GPS remains pending, with no manual
   fallback. Individual valid GPS permanently locks the venue immediately.
3. Both confirmations unlock the camera for ten minutes. Each person captures
   one square photo; only two fresh photos plus both confirmations complete the
   meal. Expired pending photos can be retaken after refreshing confirmation.
   Completion/credit and notification writes share one serialized transaction.
4. Before the first confirmation either participant may propose another canteen;
   only the counterpart can accept it, or either may reject/withdraw. Version
   checks prevent applying stale proposals. First confirmation expires a pending
   proposal. Lock remains after receipt expiration and completion.
5. Each participant may optionally select their own shop once, after the venue
   locks, including after completion. Different shops in the same canteen are
   allowed; repeating the same choice is idempotent. Shop choice does not alter
   meal time or streak credit.

The meal timeline displays information and two rounded 1:1 photos side by side.
Reanimated reveal progress follows each card's visible scroll position; opening
the detail sheet draws out the two cards. Reduced motion renders static photos.
The list is virtualized. Flames use milestones 1/3/7/14/30 and progressively warm,
red, purple and blue accents; the UI calls the counter points. Existing credit
policy remains max3/day/pair (Taiwan), >=3h spacing, 72h continuity, recovery twice
per month within the existing 48h window. Completion may earn no additional
point when the spacing/cap disallows it.

Historical V1 completions/streak events and albums remain readable under current
permissions. They are not credited again or assigned fabricated venue/photos.
Legacy pending invitations must be cancelled/reinvited. Historical albums are
read-only; new photos use the two-camera flow, including for older accounts.

## Temporary dorm mode

`TOGETHER_GPS_ENABLED=false` is explicitly authorized for local testing. The server
default is true; the development `.env.example` opts into false. A new session
snapshots `confirmation_mode=test` or `gps`; the client cannot choose this field.
Test mode requests `method=test` without a location, requires both participants'
recent button confirmations and both camera photos, and follows the same locks,
spacing/caps/recovery. A banner and each test meal say GPS is disabled. Test points
use the same local streak; this is a development switch, not a separate sandbox
counter. Tests are not promoted to GPS verification when the switch is restored.

The old physical `verification` column retains its original CHECK constraint:
completed test meals store NULL there and permanently retain
`confirmation_mode=test`; API presentation returns `verification=test`. Pending
test meals cannot continue when testing is disabled; cancel/reinvite. Existing
GPS invitations cannot use test confirmation when the global flag is false.
Restart the backend after changing the environment variable.

## Venue provenance

`docs/data/nthu-venues.json` supplies Xiao Chi Bu (McDonald's), Shuimu
(FamilyMart), and Fengyun building. Coordinates come from the place markers
(`!3d`/`!4d`, not map viewport centers) behind NTHU OGA's dining links, resolved
2026-10-15. The 100m building radius is a configurable implementation default,
not a surveyed stall boundary. Shuimu and Fengyun radii overlap; venue membership
checks do not identify an individual stall. On-site accuracy remains to test.
No menu prices, dishes, opening hours or precise shop coordinates are invented.
FamilyMart's shop name is leader-supplied; its building anchor is sourced from NTHU.

Configuration is local and repeatable with collision checks:
`python -m app.modules.food.venues ../docs/data/nthu-venues.json` from backend.
It inserts only matching reserved catalog IDs (1001–1003), never overwrites a
different existing row, and leaves existing meal snapshots and DEMO data intact.
The launcher runs it after migration. There is no runtime Maps API dependency.

Sources: [NTHU dining directory](https://oga.site.nthu.edu.tw/p/406-1524-252538,r10325.php?Lang=en),
[Xiao Chi Bu](https://goo.gl/maps/nsCnxDtBtgrFT4Vq8),
[Shuimu](https://goo.gl/maps/6H5vBBmfezozYtbf7),
[Fengyun](https://goo.gl/maps/VH1F6e3MXzc6GPW99),
[NTHU Xiao Chi Bu/McDonald's listing](https://yushan.site.nthu.edu.tw/p/412-1518-17642.php?Lang=zh-tw).

## Notifications and unread state

SQLite events cover friend request/accept, follow, post like/comment, meal
invite/accept/first confirmation/photo/completion/cancel, and venue changes.
No self-notifications, poll identity notices, generic new-feed-post dots or OS
push. Events are created with the underlying transaction; transition retries
do not duplicate activity. Removed likes/comments, superseded pending invitations,
blocks and revoked access invalidate or hide corresponding activity.

The center supports All/Unread, pagination, explicit per-row read and read-all.
The bell, Social/Together tabs, incoming requests and target items show accessible
unread dots/counts. Merely visiting a tab never marks everything read. Opening
an exact target acknowledges the relevant visible content; references beyond
page one are loaded directly. Read timestamps are server-owned and persist over
sign-in. Summary/list/read use the same current visibility checks; read-all is
bounded by a server watermark so later arrivals remain unread.

One provider polls foreground activity about every15s, coalesces requests, backs
off on errors, clears old-account state, and pauses while hidden/backgrounded.
Initial history does not replay banners. There is no cloud/push permission.

## Migration and validation

Migration0007 is additive over0006: venue locations/shops; post purpose/shop;
likes/comments/poll options/votes; Together policy/venue snapshots/mode; proposals,
participant photos/shops; capture tickets; notification/read state. Old media_key
is NOT NULL, so text-only posts store an empty sentinel, exposed as image_path=null.
Original columns/values are preserved and tested; no old migration is edited.
`scripts/migrate_local.py` backs up a saved database before upgrading, verifies
original rows/columns and integrity/FKs. Private data/backups are ignored.

See `docs/API.md`, `docs/SCHEMA.md`, generated `docs/openapi.json`, and the task
handoff for actual test results, platform limitations and integration follow-up.
