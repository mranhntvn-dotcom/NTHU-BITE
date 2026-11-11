# Avatar, Social, and Together V2 proposal

**Implementation update; 2026-10-15:** the leader requested full implementation, changeable poll votes, canteen lock after first confirmation, and temporary GPS-free dorm testing. [Current contract](SHARED-SOCIAL-TOGETHER-V2.md) and [implementation handoff](../handoffs/SHARED-SOCIAL-TOGETHER-V2.md) supersede historical OPEN/unimplemented statements below.

Original date2026-10-14; updated2026-10-15. Direct assignment, no GitHub Issue. Original status: **product requirements recorded; detailed design for review, no runtime implementation**. Continues rather than replaces [the notification plan](SHARED-NOTIFICATIONS-PLAN.md).

## User-confirmed requirements

- Avatar positioning/crop before saving.
- Post-specific aspect ratio; new post/Together images captured in-app, no gallery selection. Avatars are exempt from camera-only restrictions.
- Purposes: Question, Meal blog, Poll; optional Question image; optional dining context; likes/comments.
- Together: choose dining location -> invitation -> acceptance -> both confirm GPS at location -> each captures one rounded square photo.
- Invalid GPS remains pending/retry; no manual completion. Both valid GPS and both photos required in GPS mode.
- Preserve current streak rules; add flame milestones. Completed meal and credited point are distinct.
- Blog ratio **4:5**; Together **1:1**.
- Mandatory canteen; counterpart-approved change proposals. Shop optional, may be added after eating. **Each person chooses their own shop at most once**, potentially different shops.
- Completed meal box with information/two side-by-side images and playing-card reveal on opening/scroll.

These were new directions relative to V1; proposal/OPEN values below were not user decisions at original planning time.

## Original code and dependencies

AvatarEditor selected an image with centered circular preview but lacked positioning/zoom. PhotoComposer used library selection for posts/Memories. Posts required an image/caption<=1000 without purposes/likes/comments/polls. BitePhoto used image-native ratio; 4:3 placeholder. Albums allowed multiple post-completion contributions, unlike V2 mandatory completion photos.

Together originally completed on mutual GPS/manual confirmation. GPS compared pair distance<=100m, accuracy<=50m, receipts<=120s, without venue geofence. location.ts was browser-only then. Streak:3/day/pair/Taiwan, >=3h; 72h continuity; 2 recoveries/month/pair with 48h post-lapse window.

Food had Canteen/Dish without geofence coordinates or child shops. Do not fabricate DEMO coordinates as real locations. A must source/review them. Shared screen ScrollView is unsuitable for a long animated timeline; use a virtualized scrolling container rather than nesting vertical FlatList inside it.

## Avatar and photo ratios

Library avatar -> positioning screen -> pan/pinch/slider; 90-degree rotation/reset -> circular preview -> save/cancel. Output square1:1 with circular display mask. Bound pan/zoom to avoid empty regions. Saved pixels must match preview, EXIF orientation, and front-camera mirroring. Cancel/failure preserves old avatar. +/-/reset support nongesture interaction. Reader scope stays unchanged.

| Image | Ratio | Presentation |
| --- | --- | --- |
|Avatar |1:1 |Circular preview/display |
|Blog |4:5, selected |Consistent camera/crop/feed frame |
|Optional Question image |Proposed4:5 |No generated image for text-only questions |
|Together photos |1:1 |Rounded14-16dp, side by side |

Do not destructively recrop legacy images; keep full viewing. Placeholders match new ratios. Actually crop output, not only resizeMode=cover. Rounded corners are display properties, not baked into bitmap.

## Social purposes and interaction

Purpose is independent from Private/Friends/Community; default Private remains. Purpose/venue never widens audience.

| Purpose | Content | Photo | Location |
| --- | --- | --- | --- |
|Question |Required question |Optional fresh camera photo |Optional |
|Meal blog |Meal-sharing text |Proposed one required4:5 camera image |Optional |
|Poll |Question/options |Proposed no image initially |Optional |

Choose purpose first, adapt fields/validation, preserve draft if accidentally switching. No forced image for questions. Agree blog length before changing the existing1000-character limit.

Likes: at most one/user/post, toggle set/unset idempotently, server count, optional optimistic rollback without double counting. Comments: initially flat/paginated, authors delete own. Post-owner deletion of others' comments, edits/replies/mentions/reporting/moderation need decisions. Community remains authenticated.

Poll proposal:2-4 options, one answer/user, server counts/percentages. Option editing/closing/change votes/result visibility/voter identity/post-vote editing were originally OPEN; recommend aggregates without identity. Current contract resolves selected behavior. All reads/interactions recheck current audience/block, including changed audiences and media. No self-notifications for own interactions.

## Together flow

```mermaid
flowchart TD
    A[Choose Friend and required canteen] --> B[Invite]
    B --> C{Accepted?}
    C -->|No| B
    C -->|Yes| D[Both confirm venue GPS]
    D --> E{Both valid?}
    E -->|No| D
    E -->|Yes| F[Each captures one square photo]
    F --> G{Both photos received?}
    G -->|No| F
    G -->|Yes| H[Atomic completion and two-photo box]
    H --> I{Streak eligible?}
    I -->|Yes| J[One point]
    I -->|No| K[Completed without additional point]
```

Preserve Friend/participant checks, one active invitation per pair, pre-completion cancellation. No whole-session automatic expiry. Counterpart-approved venue change avoids mandatory cancel/reinvite, never silently changes agreed location.

### Canteen changes and individual shops

Canteen required; shop optional per participant. GPS checks canteen regardless of differing shops. Either proposes, counterpart accepts/rejects, proposer may withdraw; one open request recommended. Existing agreed canteen remains effective while pending; proposer cannot self-accept.

Original proposal: accepted change increments venue_version, invalidates old receipts/tickets, resets GPS to new canteen. Old-location photos cannot complete a new-location meal. If photos exist, retake/retention UX needs a decision; never silently erase partner data. Originally allowing changes after photo/completion was OPEN; recommend post-completion lock. Current contract instead permanently locks after first valid confirmation.

Expected venue/request versions prevent concurrent/stale proposals overwriting newer state. Acceptance/invalidation/completion blocking share a transaction to avoid racing the second photo.

Each participant has nullable shop_id/selection timestamp. Missing shop never blocks invitation/GPS/photo/completion/credit and may be filled after meal. Proposed official choice starts after acceptance; current contract permits choice after lock. Caller chooses only their own shop in effective canteen; null -> valid shop once, retry same choice idempotent, later replacement rejected. Draft/preview does not consume choice; saving warns **Shop choice cannot be changed**. Box shows shared canteen and each selected shop without invented labels. Late shop selection changes neither completion time nor credit. Original locked-shop/new-canteen conflict was OPEN; current early canteen lock resolves the approved path without silently resetting choices.

Separate lifecycle invited/accepted/completed/cancelled from per-person GPS/photo progress. UI derives waiting-for-acceptance/GPS/your-photo/partner-photo. Do not add enums without contract review.

### Venue and GPS

Choose server-managed catalog canteen, not client-provided geofence coordinates. Child shops belong to that canteen; Social can reference the same objects, not a duplicate location list. Independent outside venues would require expanded scope review.

Each person must be inside the agreed venue, not merely near each other. Retain pair<=100m, accuracy<=50m, freshness<=120s unless approved otherwise. Original radius/boundary formula/coordinate source were OPEN; recommend sourced owner-approved per-venue configuration, no fabricated global location or accuracy-based silent expansion. Outdoor GPS cannot reliably identify an indoor stall; label canteen GPS and user-selected shop honestly.

Request foreground location only when confirming; no background tracking. Raw GPS remains transient, excluded from boxes/logs/notifications/media metadata; retain only verdict/venue/version/server audit time needed. Missing permission/weak/outside/stale readings keep pending with retry/cancel, no manual success/credit bypass in V2.

### Camera, photos, completion

Open camera only after required valid confirmation progress. Each person captures/previews/crops/retakes their own square photo before sending, without library/file/paste selection for new posts/Together. Exactly one accepted completion photo per participant, unique(session_id,user_id); one person cannot provide both. Old append-only albums are not completion proof.

Backend still receives/stores private images. Client user_id/source=camera/EXIF is not evidence. Propose short-lived user/session/purpose/server-time capture ticket, one-time transactional consume, operation-ID idempotent retries. GPS-to-photo TTL originally OPEN, suggested10 minutes then fresh confirmation. Ticket prevents context/time replay, not all forged images/GPS. Reject missing tickets for V2 and block legacy endpoint bypasses.

Only after both stored photos and valid verdicts/tickets atomically complete, credit if eligible, notify. Retries/concurrent upload/replacement/cancel/media failure never double-credit. One saved photo keeps session pending with honest waiting state. Cancelled photos earn no credit; cancelled-photo retention and completed-photo edit/delete remain policy decisions. Boxes remain private to current-Friend participants, never auto-published; public sharing needs separate mutual-consent policy.

## Meal box and card-reveal animation

Show canteen, optional personal shops, completion time, participant names, verification label, actual credit result, two attributed square photos in stable order independent of response order. Narrow preview still uses two columns with larger-photo opening; large fonts cannot overflow/hide controls.

Starting proposal: slightly overlapping cards, left-4deg/right+4deg, scale0.96; reveal into columns, rotation0, scale1 using transforms/opacity, not list dimensions. Avoid covering nearby controls.

Scroll progress follows box moving from about 85% to50% of viewport height; calculate only nearby boxes, reverse from current position, measure actual viewport/safe area/header/virtualization, key by session ID rather than index. Tap opens detail from current card position with gentle300-400ms spring; closing reverses and input stays interruptible. Tap controls detail; scroll controls preview, avoiding simultaneous competing reveals. Reduced motion uses static photos/short fade.

These are prototype starting values, not measured device-performance commitments. Reuse Reanimated shared values/worklets for native scroll, no per-frame setState/new animation library.

## Streak flames without policy changes

Keep3/day/pair,>=3h; 72h continuity; 2/month recovery; 48h window. Milestones use current point count, not consecutive days. Completed but uncredited meals retain photos with **Meal completed; no additional streak point**.

| Proposed count | Appearance |
| --- | --- |
|0 |Gray outline/unstarted |
|1-2 |Orange |
|3-6 |Deeper orange |
|7-13 |Red |
|14-29 |Purple |
|30+ |Blue |

Threshold/colors were proposals; current contract selects 1/3/7/14/30. Blue is distinct from prohibited green. Include numeric/text labels. active/recoverable/expired is separate from tier; expired cannot appear active merely due to color. Brief celebration only on a real server-confirmed milestone, not loops/app-open replay. Show recovery/quota clearly.

## Notifications/unread integration

Retain Friend/Follow events; add invite/accept, counterpart's first valid confirmation, photo progress, completion, selected milestones. Coalesce obsolete waiting reminders after completion; no self-notifications. Social likes/comments may group by post/limit banners; comments open exact rows. Per-vote notices are not default; poll close/result notices need decided policy. Recheck permission when reading. Unread is distinct from waiting-GPS/photo.

Venue proposal notifies responder and outcome to proposer. Reading never accepts a proposal. Use current request/version targets, not expired acceptance controls.

## Contracts, ownership, migrations

High impact: completion/media/privacy/streak integration and native permissions/build config; leader/A/B/C review detailed contract before implementation. Already answered GPS/completion/streak and 4:5 choices need no repeated permission questions; unresolved dependencies still need decisions.

| Owner | Proposed scope |
| --- | --- |
|A/Food |Venues/shops, sourced coordinates, geofence config, public interface |
|B/Accounts-Social |Avatar crop, purposes/camera posts, likes/comments/polls/access |
|C/Together |Venue invitations/GPS/photos/atomic completion/timeline/flames |
|Shared/integrator |Capture/camera interfaces, API/types, registration, migration/config, notifications, tokens/components |

Expected files: Food models/schemas/interface/importers; AvatarEditor/auth validation if inputs change; Social models/schemas/router/composer/detail; Together models/schemas/router/locations/policy/MemoryAlbum/screen; shared API/types/UI/camera/crop/package/config; migrations/tests/docs. Convert to exact allowed paths in implementation assignment; never edit ownership policy to evade scope.

Proposed data: versioned venues/shop parents, post purpose/nullable image, likes/comments/polls/options/votes, session venue/policy/version, venue proposals, nullable once-only participant shops, GPS verdicts, unique completion photos, capture/idempotency tickets, notifications. Caption limits/types/nullability/media/errors need API/schema/OpenAPI/client contracts in the same PR, not UI-only edits.

Review sequence: decide contracts/OPEN/locations -> avatar/crop/camera -> Social interactions -> Together server/GPS/photos -> box/flames -> notifications/regression. Do not estimate completion before venue sourcing/device camera/GPS trials.

Preserve history with policy versions: no recredit/fabricated venue/photos on completed V1; old posts retain original images/legacy provenance. Pending V1 originally needed a grandfather/cancel-reinvite decision; current contract chooses cancel/reinvite. Original proposal retained append-only albums; current contract makes historical albums read-only. Prefer additive migrations, review SQLite rebuilds for constraints/nullability, back up/rehearse synthetic copies. Original planning did not migrate the saved local database.

## Tools and feasibility sources

Expo SDK55 was checked against official docs:

- [Expo Camera](https://docs.expo.dev/versions/v55.0.0/sdk/camera/): CameraView, permissions, unmount on lost focus.
- [Expo Location](https://docs.expo.dev/versions/v55.0.0/sdk/location/): native foreground adapter candidate.
- [ImageManipulator](https://docs.expo.dev/versions/v55.0.0/sdk/imagemanipulator/): crop/rotate/resize candidate; backend still validates/strips metadata.
- [Reanimated scroll](https://docs.swmansion.com/react-native-reanimated/docs/scroll/useAnimatedScrollHandler/): shared-value scroll integration with existing package.
- [Browser secure camera context](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia): permission/HTTPS or localhost; phone HTTP LAN is different.

At planning time camera/location/manipulator dependencies were not declared/installed and config unchanged. Consider existing Pillow backend crop plus client preview to reduce dependencies. Current V2 subsequently added approved SDK packages. Laptop localhost success never proves phone LAN camera/GPS or native acceptance.

## Implementation verification required

- Crop pan/zoom/rotation/bounds/orientation/mirror/save/cancel/failure/privacy; preview pixels match stored output on web/native.
- Purpose-discriminated validation, text Question, ratio/camera/no legacy gallery bypass, legacy reads, invalid venue.
- Likes/comments/polls auth/audience/block/idempotency/concurrency/count/text/options/cursors/delete/revocation/repeat votes.
- Both outside venue fail despite proximity; one inside insufficient; threshold/freshness/accuracy/permission/restart/changed venue/no manual bypass. Synthetic GPS tests are separate from field trials.
- Two photos required, no acting for partner, ticket expiry/replay/cross-user/session, retry/cancel/parallel upload/media rollback/unique credit, unchanged spacing/caps/recovery.
- Counterpart-only venue acceptance/reject/withdraw/version races with GPS/photo/completion; old proofs unusable. Shop optional/once-only/own/current-canteen/idempotent; late choice never changes credit/time.
- Correct waiting states/off-page notification targets/two-column layout/long virtualized timeline/reverse scroll/interruptions/reduced motion/large fonts/screen reader/sidebar/physical phones.
- Preserve V1 posts/sessions/credits/Memories, no fake proof; migration tests/full backend/Ruff/client tests/typecheck/lint/web export, reviewed-base scope and manual shared-path review.

## Originally OPEN details

Coordinate sources/radius/boundary, GPS-camera TTL, poll/moderation/blog length, flame thresholds/colors, pending V1/cancelled-photo retention, changes after GPS/photo/completion, and once-only shop conflicts. Mandatory canteen/optional individual shop were already settled. Current V2 contract resolves selected choices; unresolved policies remain OPEN. Do not defer independent planning, but do not implement dependent unapproved contracts.
