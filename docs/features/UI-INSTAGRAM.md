# UI-INSTAGRAM - Remove green and adopt Instagram styling

**Assignment:** Direct project-leader request, 2026-10-11.

**Authority:** [DECISIONS.md](../../DECISIONS.md) and
[DESIGN_SYSTEM.md](../../DESIGN_SYSTEM.md). The leader rejects green and requests
the closest practical Instagram appearance across the app. This supersedes the
previous pastel palette and other screens' appearance references.

## Scope and impact

Medium visual change to shared tokens/components and navigation presentation,
explicitly authorized by this assignment. Keep the same five routes and their
ordering, existing API/schema, authentication, bearer media and private audience.
Existing feature ownership requires review before integration. No new dependency,
remote font, cloud service, paid asset, merge or publication is part of this task.

Apply the already selected frontend-design/apple-design skills: content first,
platform typography, immediate press/focus feedback, predictable modal tasks and
static reduced-motion-compatible transitions. The user's Instagram appearance
takes precedence over incompatible skill examples.

## Observable changes

- Remove all green tokens and hard-coded green interface colors, including
  selected controls, vegan tiles, nutrition, avatar fallback and status summaries.
  User-provided photos are not recolored.
- White pages, black text/icons/buttons, gray dividers and compact controls;
  pink/purple are restricted to a small decorative profile-avatar border.
- Social: narrow continuous feed, wordmark/create action, author/avatar header,
  edge-to-edge original-ratio photos and inline author/caption. Existing delete
  confirmation, dish reference, paging and full-photo view still work.
- Discover: two/three-column square Explore grid, search and expandable filters,
  TWD prices, real dish actions, labeled DEMO and missing-photo states.
- Profile: avatar/name/bio, adjacent edit controls, actual own-post three-column
  grid and working posts/history shortcuts. Do not invent follower/like counts.
- Planner/Together: neutral rows and summaries with existing working actions;
  unknown nutrition remains unavailable, candidate preview is not a saved plan.
- Memories: tightly spaced three-column square photos with contributor/date/
  caption and full-photo view. Participant-only access remains enforced.
- Web >=1000px: 220px left sidebar; smaller web/native: bottom bar with safe-area
  padding. Tabs retain events, prevention, long press and accessible selection.

## Checks and delivery

Run existing Node tests, strict TypeScript, ESLint and cache-clean test/normal Expo
exports. Real Edge review should cover 320/390/1280px, selected vegan filter,
private post/photo detail, avatar upload/profile grid and desktop sidebar.
Check overflow, 48pt navigation targets and computed green interface colors.
Preserve older screenshots; current artifacts use instagram-*.png.

Record actual results and any failed attempts in
[the task handoff](../handoffs/UI-INSTAGRAM.md). Python product behavior is outside
this visual change; the screenshot fixture alone changes from green to purple.
Physical device/accessibility/release checks remain separate. Nutrition data,
day-plan retention, partner avatar readers and approved food imagery remain OPEN.
