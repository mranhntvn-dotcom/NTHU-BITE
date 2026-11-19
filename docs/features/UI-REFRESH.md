# UI-REFRESH — Interface, avatar and daily nutrition requirements

> **Latest visual override:** The leader rejects green and requests Instagram styling for all tabs. [UI-INSTAGRAM.md](UI-INSTAGRAM.md) supersedes earlier palette/appearance instructions; feature and access requirements remain applicable.

**Source:** direct project-leader request, 2026-10-11.

**Status:** requirements updated; implementation not started by this task.

**Subsequent implementation:** the leader requested implementation and explicitly
selected apple-design. See [implementation contract](UI-REFRESH-IMPLEMENTATION.md)
and [handoff](../handoffs/UI-REFRESH.md) for the delivered visual/own-avatar slice
and its actual tests. Saved daily nutrition/plans remain incomplete.

**Authority:** [DECISIONS.md](../../DECISIONS.md),
[PRODUCT_SCOPE.md](../../PRODUCT_SCOPE.md),
[DESIGN_SYSTEM.md](../../DESIGN_SYSTEM.md).

**Task:** documentation update on the existing feature/mvp-completion branch;
no new GitHub Issue is claimed.

## Goal and shared requirements

Replace the generic form/card presentation with white, photo-led layouts using
pastel green, red/coral and purple. Required references are Instagram Home for
Social, ShopeeFood for Discover, MyFitnessPal for Planner, and Locket + Strava
for Together and Memories. Profile additionally needs an avatar; Planner needs
nutrition for the plan selected for a day.

Keep the five tabs, local FastAPI/SQLite architecture, shared tokens/components,
server authorization and the agreed Together/streak policy. Reference apps guide
layout; they do not require their integrations or every feature they contain.
Likes/comments/friends, public Social, notifications, widgets, exercise tracking
and shared memory editing/deletion are outside this authorized refresh unless
separately approved. Show actions only when they have working behavior.

All screens need loading, empty, retry/error and unauthorized-session states;
photos need missing/loading/error fallbacks. Keep primary content above long
forms using sheets, compact filters or progressive disclosure. Reuse the current
API client, photo handling, session provider and shared controls where suitable.
Implementation must reconcile these targets with actual source, not doc examples.

## Social — Instagram Home direction (owner B)

Required layout: compact Social header and create-post action, followed by a
vertical image feed. Each entry groups author avatar/name, date, image, caption
and an optional dish/canteen link. Give the image most of the space; preserve
photo aspect ratio and offer a full-image view rather than hiding content with
an arbitrary crop. Long captions expand without covering the photo or controls.

Work items:

- [ ] Replace the form-first page with feed-first composition; move photo chooser,
  preview, caption and food-link inputs into a focused composer.
- [ ] Render chronological own-post feed, with pagination/load-more, skeletons,
  empty-state posting action and retry preserving already loaded content.
- [ ] Add author/avatar row, authenticated photo display, food link and owner
  deletion confirmation; show a safe fallback while avatar is unavailable.
- [ ] Keep existing Discover-to-composer dish linking and return context.
- [ ] Keep visibility explicitly private until audience policies are resolved;
  do not populate the feed with other users or invent engagement counts.

Acceptance: create from Social or Discover, preview/upload, see the new photo and
caption in the feed, open it, and delete only an owned post. Outsiders cannot
fetch the image. No decorative action behaves as a dead button.

## Discover — ShopeeFood direction (owner A)

Required layout: useful search near the top, compact venue/diet/budget filters,
photo-led food entries and unmistakable TWD prices. The first food results must
be visible without scrolling past a large slogan or the entire filter form.
Use a readable list on narrow screens and a responsive grid on wider web screens.

Work items:

- [ ] Add clear search/reset and compact category/filter chips connected to the
  real query; retain a visible applied-filter summary and explicit apply behavior.
- [ ] Give dish entries image/fallback, dish name, venue, price and supported diet
  labels; keep synthetic data visibly marked without drowning out food content.
- [ ] Provide an inspectable dish detail view using existing data, with actions
  to plan meals or compose a dish-linked post.
- [ ] Define approved catalog-photo provenance and media contract before adding
  images. Unavailable assets use consistent placeholders, not fictional campus
  photographs. Nutrition detail links wait for the reviewed nutrition contract.
- [ ] Preserve real no-results, unavailable dishes, filter reset, pagination and
  request cancellation/retry; add no invented rating, distance or delivery time.

Acceptance: search/filter changes produce correct real API results; price and
venue are readable at 320px; missing images do not collapse rows; no synthetic
venue or image is presented as verified campus data. Ordering/payment/delivery
are not requirements of this food-discovery reference.

## Planner — MyFitnessPal direction (owner A)

Required layout: selected date/Today control, a daily selected-plan summary,
budget total/remaining, planned nutrition, then meal sections and compact
generate/select/replace actions. Options are candidates; only the selected
plan contributes to the day's summary. Suggested meal grouping is breakfast,
lunch and dinner for the existing 1–3-meal flow; exact slot mapping needs review.

Work items:

- [ ] Retain valid budget 1..3000 TWD, 1..3 distinct meals, diet/preferences,
  server-side recommendations and explicit no-match.
- [ ] Let the user choose one generated option for a selected day. Proposed
  persistence: one private saved selected plan per user/Asia-Taipei date,
  replaceable by its owner. Review date bounds/history/retention and mutation
  contract before implementation; current API only returns unsaved options.
- [ ] Display **planned energy (kcal), protein (g), carbohydrate (g), fat (g)**
  for the selected day's plan, plus per-meal values and budget.
  Use a compact energy summary and labeled macro rows/bars with numeric values;
  green/red/purple may distinguish macros, with text labels as well as color.
- [ ] Include serving basis, nutrition provenance/verification information and
  demo/estimate labels in meal detail. No automatic targets or medical advice.
- [ ] Refresh summaries after selecting/replacing a plan and switching dates;
  prevent stale requests from mixing days or plans. Preview candidates separately.
- [ ] Show clear no-plan, nutrition-unavailable and partially-known states.

Nutrition requirements:

- Values represent catalog-backed servings in **planned meals**, not food actually
  consumed, calories burned or compliance with a personal health target.
- Backend owns aggregation and validates finite, nonnegative values and units.
  Sum each nutrient independently from the selected plan's meal/serving snapshots;
  never sum across alternative options. Round for display after aggregation.
- Null/missing is unknown; a verified numerical zero stays zero. Do not replace
  missing values with zero or infer kcal from unapproved macro assumptions.
- If a metric is missing for any meal, label that metric's known subtotal as
  partial and show coverage (for example, "2 of 3 meals have energy data").
  Fully unknown values display "Not available"; an empty plan is "No plan yet".
- User-visible nutrition data needs per-serving units, source, verification date
  and data status. Exact storage fields, bounds and source policy require review.
  Synthetic fixtures must stay clearly labeled demo, separated from verified data.
- Do not introduce a paid/cloud nutrition lookup or scrape another app. Existing
  importer still rejects nutrition; extending it requires validation and contract
  changes, not just placing extra fields in a JSON file.
- Goals/progress-to-goal, consumed meal logging, body metrics, exercise, additional
  micronutrients and editable quantities remain separate proposed scope. Show
  neutral numeric summaries without inventing a default calorie target.

Acceptance: choose a daily plan and see the correct selected meals, cost and
four planned nutrient metrics. Replacing/changing the date updates all values
together. Partial and absent data remain distinguishable from valid zero;
unselected alternatives never inflate totals; another user's plan is inaccessible.

## Together — Locket + Strava direction (owner C)

Required layout: partner identity/photo context, a compact actionable invitation
or check-in status, pair streak/recovery summary and a dated meal activity list.
Use Locket's photo intimacy and Strava's activity/stat hierarchy as references;
the shared activity is a meal, not a sports route.

Work items:

- [ ] Show partner/name/avatar fallback, selected-pair context, invitation actions
  and who still needs to accept/confirm; make completed and cancelled states clear.
- [ ] Present foreground GPS attempt and labeled manual fallback next to the
  confirmation action; explain retry without revealing precise coordinates.
- [ ] Group streak count, continuity/recovery state and remaining recovery uses;
  show recovery only when applicable, with its successful-check-in requirement.
- [ ] Build participant-only dated completed-meal activity entries with linked
  Memories/photos; distinguish completed sessions from credited streak events.
- [ ] Preserve focused polling and idempotent invite/confirm/recovery behavior;
  keep current 3/day, >=3h, 72h/48h and Taiwan-month rules unchanged.

Acceptance: two accounts can invite/accept/confirm/cancel as permitted and see
the same final session. GPS and manual labels stay distinct. Recovery usage is
spent only on successful qualifying completion. No route map or background GPS.

## Memories — Locket + Strava direction (owner C)

Required layout: photo-first album reachable from Together, a date/session
timeline, then photo detail with contributor, caption and shared meal context.
Use calm white surfaces and purple/coral accents around photos, not over them.

Work items:

- [ ] Add chronological completed-session album browsing, usable thumbnails and
  a full-image/detail view; keep session/date and contributor attribution visible.
- [ ] Provide add-photo/caption preview and upload states for either participant
  after completion; preserve append-only contribution ownership.
- [ ] Link back to the meal session/pair and preserve position on return.
- [ ] Handle empty albums, failed images, large albums and unauthorized access;
  do not add edit/delete, public share or download controls without policy review.

Acceptance: both participants can add/view a completed-session memory; outsiders
cannot list/read its media. Dates and attribution remain legible and a missing
thumbnail does not block other memories or navigation.

## Profile — avatar addition (owner B, media/shared UI review)

Required layout: prominent avatar with initials fallback, display name and bio,
then profile editing and existing posts/history shortcuts.
Use a circular avatar with consistent shared sizes; preview the visible crop
before save and retain an accessible name/fallback when the photo fails to load.

Work items:

- [ ] Add choose-photo, preview, cancel, save, replace and remove-avatar flow;
  explain denied picker permission and invalid/oversized images with retry.
- [ ] Display the saved avatar on Profile and wherever the approved reader policy
  permits; Social self-avatar and Together partner-avatar use one shared component.
  Partner display remains fallback until its reader policy is approved.
- [ ] Reuse local image sanitization and private authenticated serving: validate
  signatures/pixel/body bounds, strip metadata, generate paths, and prevent traversal.
- [ ] Only the authenticated owner can mutate an avatar. Proposed reader scope is
  owner-only first; confirmed-partner visibility needs explicit approval. No public
  avatar directory, email exposure, client owner ID or token-bearing image URL.
- [ ] Save DB/media changes consistently; a failed replacement retains the old
  avatar. Clean up replaced/removed files and previews; avoid stale cached images.
- [ ] Review upload bounds, crop/resize behavior, media lifecycle, nullable profile
  metadata and API error shapes before coding. No new dependency is assumed.

Acceptance: own avatar survives reload/re-login; cancel changes nothing; replace
shows the new image; removal restores initials; invalid upload preserves the
current avatar; a different account cannot mutate or read outside approved scope.

## Dependency, contract and impact review

| Slice | Likely affected areas | Gate before implementation |
| --- | --- | --- |
| Shared design | tokens, controls, avatars, five tab screens | Review token/typography/component changes; retain tab routes |
| Profile avatar | Auth profile response/update, local media, user metadata, TS types | Owner B + shared media/API/schema review; avatar reader decision |
| Catalog imagery | Food catalog/detail, media assets, importer, TS types | Owner A + data/source/asset permission and contract review |
| Nutrition | Food serving/source fields, importer, planner aggregation, TS types | Owner A + provenance/units/bounds/API/schema review |
| Saved daily plan | User-owned Food data, selected date/meal snapshots, planner UI | Owner A + Auth ownership/date/retention/migration review |
| Feed/pair album presentation | Existing Social/Together APIs and media | Keep current permissions; expanded audiences need separate approval |

No exact new endpoints or migration revision are defined here. Current runtime
contracts remain in [API.md](../API.md) and [SCHEMA.md](../SCHEMA.md), revision
0004 after the own-avatar slice. Further contract changes require OpenAPI/TS types, migration
preservation and no destructive recreation of the saved local DB.

## Delivery breakdown and verification

Suggested implementation order: shared design and rendered screen layouts;
avatar after reader/media review; nutrition data and daily-plan contracts after
owner decisions; then complete all six screen journeys and integration review.
Split ownership into estimable Issues; do not silently expand this docs task.

- [ ] Capture before/after screenshots for all five tabs and Memories/detail at
  320/390px and 1280px; reviewer compares them with the layout requirements.
- [ ] Check device safe areas, keyboard, long names/captions, 200% text scaling,
  focus/labels, text contrast, reduced motion and failed/missing photos.
- [ ] Avatar API tests: unauthenticated/nonowner access, invalid images, failed
  replacement cleanup, removal/idempotency and persisted profile/media behavior.
- [ ] Nutrition tests: zero/null/partial/all-missing, units/servings, aggregate
  rounding, invalid/overflow values and no fabricated source/calorie values.
- [ ] Daily-plan tests: selection vs alternatives, replacement, empty date,
  Taiwan date boundary, user isolation, reload and stale-response handling.
- [ ] Migration/import tests preserve existing users, sessions, catalog, posts,
  Together records and private media; invalid imports remain atomic.
- [ ] Run Python unit/API tests, client behavior tests, TS typecheck, lint, web
  build and real multi-account workflows; record browser sandbox failures honestly.
- [ ] Inspect rendered UI on real iOS/Android and test two-device Together/GPS;
  automated checks alone cannot mark design acceptance complete.

Requirements-only completion must record documentation checks separately from
future implementation tests. The prior MVP verification is historical evidence,
not proof that this redesigned UI or either new feature exists.
