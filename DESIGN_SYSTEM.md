# NTHU BITE Design System

## Product language — 2026-10-15

All app interface text and maintained project documentation use English, including
labels, accessibility text, permission prompts, validation/errors, empty states,
onboarding and server-generated explanations. Preserve user-generated content
and verified proper names. This requirement does not add a language switch or
change the meaning of existing API values. See DECISIONS.md.

## Social/Together V2 — 2026-10-15

New blog/question photos use4:5; legacy images keep their content. Together uses
two rounded square photos beside each other, with viewport-driven card-draw
transforms and a restrained opening spring; reduced motion renders static cards.
Avatar crop provides drag/pinch, zoom buttons, rotate/reset and circular preview.
Unread activity uses the semantic red notification token and accessible labels
on the bell, five-tab navigation and exact target rows, without changing routes.
Flame milestones1/3/7/14/30 use orange/red/purple/blue; no green. Dorm test labels
must remain visible on every test meal, including after GPS is restored.
See [the current contract](docs/features/SHARED-SOCIAL-TOGETHER-V2.md).

## Current authority - Instagram refinement, 2026-10-11

The project leader explicitly rejected green and requested the closest practical
Instagram style. This supersedes the earlier green/red/purple pastel requirement
and earlier visual references for the other screens. All tabs now use the same
Instagram-inspired visual language. Functional food/planning/Together requirements
remain applicable. See [UI-INSTAGRAM.md](docs/features/UI-INSTAGRAM.md).

The previously requested apple-design skill still informs platform typography,
instant press feedback, predictable interactions and reduced-motion support.
The leader's Instagram appearance takes priority over conflicting skill examples.

## Visual identity

White surfaces, black text/icons, thin gray separators, compact controls, large
photos and circular avatars. Color is used sparingly for the profile avatar's
pink/purple decorative ring, keyboard focus and errors. The ring does not imply
Stories or unseen content. No green belongs in interface tokens or status colors;
user-selected photos retain their original colors.

| Role | Current token | Use |
| --- | --- | --- |
| Background/surface | #FFFFFF | All pages and modal surfaces |
| Text/primary | #000000 | Text, icons, selected controls, primary buttons |
| Secondary/muted | #666666 | Supporting text and timestamps |
| Neutral | #F5F5F5 | Inputs, secondary buttons, missing-photo backgrounds |
| Border | #DBDBDB | Thin row, input and navigation separators |
| Link/focus | #0064E0 | Keyboard focus on light or black controls |
| Brand pink/purple | #C13584 / #833AB4 | Small decorative avatar border |
| Error/error surface | #B42335 / #FFF0F3 | Readable error and destructive states |

Tokens live in apps/client/src/components/tokens.ts. Normal text targets at least
4.5:1 contrast; large text and useful focus indicators target 3:1. Border gray is
structural decoration, not the sole signal of an interactive/selected state.
Selection uses black with white text; disabled and pressed states remain distinct.

## Type, controls and motion

Use native system sans for content, with compact 24pt page titles, 14-16pt body
and 13pt supporting text. BITE's locally available script wordmark provides a familiar
social-app header without downloading a font or using Instagram's trademark.
Prices and nutrition use tabular numerals. All text retains platform scaling.

Use 16pt mobile gutters, an 8pt control radius and square photo tiles. Group rows
with separators; do not return to large tinted cards. Touch targets are at least
48pt, including icon buttons and tabs. Inputs retain 16pt text. Keyboard focus
uses a visible blue border. Static modal transitions honor reduced motion;
press feedback is immediate. Do not add ornamental or blocking animations.

## Navigation and screen layouts

The same five routes remain Discover, Planner, Social, Together and Profile.
Web at widths >=1000px displays a 220px left sidebar with wordmark, icons and
labels. Smaller web/native layouts use a safe-area-aware bottom bar. Focused
icons are filled; Profile uses the current authorized avatar with initials fallback.
Tab selection emits the existing navigation events and respects cancellation.

| Screen | Current appearance and working content |
| --- | --- |
| Social | 470px maximum continuous feed, BITE wordmark/create action, author/avatar row, uncropped edge-to-edge photo, inline author/caption, timestamp and real delete/link actions |
| Discover | Explore-style square tiles: two columns on narrow screens, three on wider screens; search and expandable filters; real TWD prices, DEMO labels and honest missing-photo placeholders |
| Planner | Black/white daily candidate preview, compact generator modal and separated nutrition rows; unknown metrics remain unavailable rather than zero |
| Together | Neutral partner/streak summaries, avatar rows and separated meal activity; existing invite/confirmation/recovery actions |
| Memories | Three-column square album tiles and full-photo detail; contributor/caption/date and participant-only access |
| Profile | Avatar/name/bio, side-by-side edit controls, own-post photo grid and real post/history shortcuts; no invented follower/like counts |

## Product and media boundaries

Only show working actions. This visual request does not add public Social,
follows, likes, comments, Stories, DMs or notifications. Social remains own-post
private; Memories remain participant-only. Use BITE branding and the existing
local authenticated photo client. No remote font, image service, package or
cloud dependency is introduced. Food assets and daily nutrition/plan retention
still await their earlier product decisions; do not fabricate menus/nutrients.

## Verification and acceptance

Run client typecheck, lint, existing Node tests and cache-clean Expo exports.
Review real rendered screens at 320, 390 and 1280px, selected filter states,
post/photo detail, avatar upload and profile grid. Preserve previous screenshots
and store this revision under instagram-*.png. Check overflow, navigation targets
and absence of green in rendered UI colors. Physical iOS/Android, keyboard/safe
areas, screen readers, native font scaling and final human visual acceptance
require separate verification. Record actual outcomes in the task handoff.
