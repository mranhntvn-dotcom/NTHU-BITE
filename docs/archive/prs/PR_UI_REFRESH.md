# UI-REFRESH — apple-design frontend and own avatars

The leader rejected the existing form-heavy UI and requested white/pastel,
screen-specific layouts. This change puts food and photos first, with compact
headers, platform typography, immediate press feedback and focused modal actions.
Profile can preview/save/replace/remove a privately stored avatar. Planner previews
one candidate with honestly unavailable nutrition; saved daily nutrition remains
pending the explicit source/retention questions.

**Assignment:** direct leader request; existing feature/mvp-completion branch.

**Impact:** Medium additive shared UI/own-avatar API/schema; owner review required.

**Contracts:** nullable Profile.avatar_path; own-avatar POST/DELETE plus versioned
owner-authorized image GET; 0004 adds avatars without changing existing columns.
Saved DB backup/upgrade preserved all original rows. No dependency/cloud service,
new Social audience or Together policy change.

**Validation:** 113 Python, 37 Node, 20 script tests passed (one script skip);
typecheck, lint, Ruff, web exports, HTTP startup, OpenAPI, DB and Windows preflight
passed. Separate single-account Edge review passed at 320/390/1280px with avatar,
photo/detail, plan preview and Profile edit. Full multi-account browser gate was
denied on localhost; physical devices and daily-plan nutrition remain unverified.
Normal/test exports require a clean Expo cache to avoid reusing the test API URL.

**Review focus:** changed screen hierarchy/accessibility, avatar ownership/file
lifecycle, additive migration, outstanding product decisions and actual visual
evidence. See [handoff](../../handoffs/UI-REFRESH.md); no PR was published or merged.
