# NTHU BITE Club implementation contract

Direct assignment: SHARED-CLUB, 2026-11-08. No invented GitHub Issue.

## Authority and scope

The user now explicitly requests implementation of the previously discussed product,
following selection of Club and rejection of pastel colors. This is a coordinated
High-impact assignment spanning Food, Social, Together and shared UI/API/schema.
It supersedes the Instagram visual direction and the default dating landing screen.
Preserve existing accounts, privacy, conversations, dating history and APIs. Do not
migrate saved local data, commit unrelated work, push, merge or deploy.

## Product and implementation choices

Five tabs: Discover, Planner, Feed, Table, Profile. Preserve route identifiers for
existing deep links. The latest leader correction restores the actual selected Club composition: warm
white surfaces, forest ink/actions, rich amber and terracotta, local Bricolage/DM Sans
typography, horizontal wide navigation and the hero/catalog/table composition.
Native Reanimated and production-web GSAP provide purposeful short motion,
respecting reduced motion. This supersedes the simplified cobalt translation and
prototype-only GSAP restriction; see the refinement plan dated2026-11-08.
English interface/documentation; user content retains its language.

- Discover: existing catalog/search/filters; Bibi accepts natural language and uses
  Gemini only when the server is explicitly configured. Extract validated intent,
  filter the real catalog on the server, never invent prices/nutrition/availability.
  Local fallback is explicitly identified. No image-based calorie estimation.
- Planner: preserve existing planning; add explicit meal logging (planned does not
  mean eaten), actual spending/calorie summaries with missing-nutrition coverage,
  repeat-day/week affordances where supported. No health-grade or calorie streak
  penalties. Nutrition values remain estimates from the catalog.
- Feed: preserve posts/questions/polls and access rules; rework presentation around
  a campus bulletin. Photobooth sharing targets BITE Feed only and requires a
  deliberate publish action, never automatic publication of other people's photos.
- Table: public meal-party lobby, venue/time/capacity, create/join/leave/cancel,
  member chat using canonical conversations, explicit attendance. Capacity and
  membership enforced server-side; expired/cancelled parties cannot be joined.
  QR, if delivered, is a short-lived attendance aid, never proof of presence.
  Keep legacy dating reachable separately rather than deleting history.
- Profile: Club identity, optional self-declared faculty, server-derived CP and
  levels, campus/faculty leaderboard, private personal canteen heatmap. Leaderboard
  opt-in, account visibility and blocks/restrictions apply. Heatmap reflects logged
  meals, not GPS tracking. Neither feature is deferred to a later release.

## Interfaces and persistence

Additive REST paths `/food/bibi`, `/club/*`, `/together/parties*`; existing routes
remain compatible. One coordinated forward migration `0013` for meal logs and club
preferences, then `0014` for parties if needed. Never edit applied migrations.
All mutations identify the actor from the session, validate inputs, and use server
time for scoring. Logging and party creation use client keys for retry safety.
Expose cross-module aggregates through interfaces. CP is activity, not health:
10,000 per logged meal, bounded to four credits per Taiwan-local day; 50,000 per
qualifying photo post, bounded to one per day; party attendance bonuses must be
based on server-held events. Values are implementation defaults, not claims of
validated anti-cheating or real-world attendance. No reward for consuming more.

Gemini is an explicitly user-authorized paid test integration, optional and off
without server configuration. Never expose keys to the client or log prompts/keys;
send only the entered request and necessary catalog taxonomy, never private
profiles/photos/location. Validate model output; fixed provider origin, request
size/time bounds, per-user rate limit, no model-executed tools or SQL.

## Verification and completion

Tests on disposable databases only: unauthenticated requests, ownership, private
users and blocks, idempotency, invalid references, missing nutrition, day boundaries,
provider malformed/error responses, party capacity/expired state, migration upgrade.
Client typecheck/lint/tests, web export and responsive Playwright smoke. Native
performance, real Gemini billing/network and campus data accuracy require separate
verification and must be reported honestly. Keep a per-task progress handoff and
source-only before-images because this workspace already contains mixed dirty work.

## Scope still to prove

School SSO, real vendor menus/nutritional measurements, verified faculty identity,
full anti-cheat, push delivery, camera/device performance, four-frame native export,
and real-location attendance are not implied by a UI demo. Track each incomplete
criterion explicitly; do not call the whole product complete from screen coverage.
