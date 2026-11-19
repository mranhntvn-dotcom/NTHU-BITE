# UI implementation status


## Table/Profile checkpoint — 2026-11-08

Current behavior, exact checks, native limitations, Python measurement and live
preview preservation are recorded in [SHARED-TABLE-PROFILE](handoffs/SHARED-TABLE-PROFILE.md).
The example character is CC0; personal modeling and actual NTHU garment assets
remain deferred. Earlier entries below are historical evidence.

## FRIENDS-SOCIAL — 2026-10-11

Client adds My posts/Following/Friends/Community feeds, explicit audience picker
and owner audience editing, Follow/Unfollow/Block options, and Profile connection
management with code/QR, requests, accepted friends, followers/following and
blocks. Together now picks a Friend; old sessions explain revoked friendship and
disable shared-album/meal actions. Same five tabs and no-green appearance.

Types/lint/Node tests and web exports passed. Updated rendered multi-account
suite could not load its JavaScript due ERR_NETWORK_ACCESS_DENIED, in both normal
and escalated runs. Thus the new UI is source-written/build-verified, not rendered
or physical-device verified. Earlier UI-INSTAGRAM screenshots do not verify new
relationship flows. Live backend is still 0004; see RUNNING.md and the task handoff.

## Latest visual revision - UI-INSTAGRAM, 2026-10-11

The leader rejects green and requests Instagram styling across all tabs. The
current interface is white/black with neutral separators, compact controls,
edge-to-edge Social photos, Explore-style dish tiles, own-photo Profile grid,
three-column Memories and a responsive left sidebar/bottom bar. A small
pink/purple profile-avatar ring is decorative. No green UI tokens remain.

37 Node tests, types/lint, clean exports and real Edge single-account review at
320/390/1280px passed. Expanded multi-account acceptance remains unverified after
network denial; physical devices were not tested. Earlier nutrition/day plans
remain incomplete. Read [UI-INSTAGRAM handoff](handoffs/UI-INSTAGRAM.md).
The older pastel descriptions below are historical and superseded visually.

## UI refresh — 2026-10-11, partial implementation

The leader rejected the current presentation and requested white backgrounds
with pastel green/red/purple and specific screen references: Social/Instagram
Home, Discover/ShopeeFood, Planner/MyFitnessPal, Together and Memories/Locket +
Strava. [UI-REFRESH.md](features/UI-REFRESH.md) records the full work breakdown.
Frontend now follows the explicitly requested apple-design skill: white #FFFFFF,
platform typography, content-led layouts, instant press/focus feedback, compact
headers and separate modal tasks. Social has a photo feed/composer, Discover a
responsive dish layout/details, Together a partner/streak activity presentation,
Memories a photo grid/detail and Profile a circular avatar/edit flow.

Own-avatar upload/replace/remove and authenticated sanitized media are implemented.
The common owner-access core is delivered; partner avatar readers remain pending.
Planner has a Today header, generator modal, candidate preview and labeled
unknown kcal/protein/carbs/fat. It has no saved daily plan or nutrient data source.
Nutrition fixtures, source/serving policy, plan history and catalog imagery remain
pending the product questions. No numerical nutrition or actual food photo was
fabricated; placeholders are honest about unavailable imagery.

Single-account Edge review against a real disposable API passed at 320/390/1280px
for the UI, plan preview, private post/photo detail, avatar upload and Profile edit.
This establishes that limited boundary; it does not cover two-account Memories,
daily plans/nutrition or physical devices. The multi-account suite was blocked by
ERR_NETWORK_ACCESS_DENIED. New evidence and remaining work are in
[UI-REFRESH.md handoff](handoffs/UI-REFRESH.md).

## Earlier MVP implementation and historical evidence

Approved direction: warm white, readable charcoal text, pastel green/coral/purple,
platform sans typography and editorial headings. Token values live in
apps/client/src/components/tokens.ts; existing Expo Ionicons supply all five tabs.
No new runtime dependency was added during this resume. BiteIcon handles failed
local font loading with fallback marks; navigation labels remain available.

Shared controls have 48pt minimum targets, wrapping labels, focused input/button
borders, selected states, distinct primary/destructive actions, and error/retry/
empty/loading states. Web tabs have enough height for unclipped labels; native
tab sizing remains platform-managed. Routine tab switching has no custom animation.
No release motion/performance verification is claimed.

- Discover: collapsible filters, pending-filter explanation, clear/reset, demo
  labels, price hierarchy, optional dish-linked Social posting.
- Planner: real affordable/no-match API results, existing diet/preference controls.
- Social: photo chooser/preview, caption, optional dish reference from Discover,
  own private posts, authenticated photos, explicit deletion confirmation.
- Together: partner invitation, acceptance/cancellation, confirmation status,
  web GPS and manual fallback, focused polling, pair streak/recovery, session
  history and participant-only photo memory albums.
- Profile: persisted server profile editing, logout, own posts/history shortcuts.

Rendered core workflows passed on Edge at 320/390/1280px widths using three
synthetic accounts and a disposable real API. Screenshots were inspected in
.cache/web-screenshots. Later browser gate attempts were blocked by sandbox
ERR_NETWORK_ACCESS_DENIED; see VERIFICATION.md for the precise evidence limit.

Not run: physical iOS/Android, real GPS separation, screen reader, 200% native font
scaling, hardware keyboard/safe-area behavior, SecureStore and release performance.
Food catalog imagery has no approved/source-backed assets or dish image contract;
no fabricated campus photographs or nutrition claims were added. Social/Memory
images come from the user's selected file and are privately served.
