# UI-INSTAGRAM Handoff - Monochrome Instagram-style frontend

**Owner:** Project lead (user)

**AI agent used:** Codex; frontend-design and the previously selected apple-design

**Branch / PR / Issue:** Existing feature/mvp-completion; direct assignment;
prepared local PR description, no GitHub PR/Issue created

**Date:** 2026-10-11

**Status:** Ready for review of this visual task; earlier nutrition/plan work remains incomplete

## Summary

The leader rejected green and requested Instagram styling throughout the app.
Removed green entirely from UI tokens and states. Pages now use white, black
text/icons/buttons, gray dividers and compact controls. A small pink/purple ring
decorates the Profile avatar. User photos retain their original colors.

Social has a handwritten BITE header, 470px feed, edge-to-edge original-ratio
photos, compact author rows and inline author/caption. Discover uses a square
Explore-style two/three-column grid. Profile has adjacent edit controls and an
actual own-post three-column photo grid, refreshed on focus. Memories use a
three-column album. Planner and Together use neutral rows and summaries.

Web >=1000px gets a 220px left sidebar. Smaller web/native screens use a safe-area
bottom bar with filled selected icons and the actual own-avatar/fallback. Tab
events, prevention, long press and accessible selected state are retained.
Buttons and tabs show keyboard focus without permanent pointer focus rings.

## Changed files

- apps/client/src/components/tokens.ts and ui.tsx: palette, type, compact controls,
  wordmark, keyboard focus, edge-to-edge feed option and neutral/error grouping.
- New BiteTabBar.tsx and app/(tabs)/_layout.tsx: responsive navigation appearance.
- Social/Profile/Discover/Together and login routes: feed, own-photo grid,
  Explore tiles, neutral activity and compact sign-in presentation.
- BiteAvatar/BitePhoto/DishCard/NutritionSummary/MemoryAlbum/BiteIcon: neutral
  fallbacks, decorative avatar ring, square tiles, actual-ratio full-photo view,
  neutral nutrition rows and icon fallback.
- Client e2e/ui-review.mjs: separate instagram screenshots, selected vegan filter,
  computed green-color checks, navigation-size/sidebar checks and profile photos.
  workflows.mjs: semantic tab selectors and persisted-name check on Profile.
- scripts/web_smoke.py: synthetic fixture photo is purple rather than green.
- Root design/decision/scope and related docs: latest user authority, requirements,
  verification/status/recovery/index, checkpoint and prepared PR description.

## API / schema / shared-contract impact

Medium shared visual change explicitly authorized by the leader. Same five route
names/order; no product API, schema, DB migration, authentication/session, GPS,
streak, media access or audience change. No dependency or cloud service added.
Existing unrelated staged/unstaged work is preserved. Review before integration.

## Actual tests and results

- npm.cmd test: **37 passed**.
- npm.cmd run typecheck and npm.cmd run lint: **passed**, including final UI code.
- node e2e/export-test.mjs and npm.cmd run export:web -- --clear: **passed**.
  Final bundle inspection confirms test API 127.0.0.1:8765 and normal API
  localhost:8000; old green tokens are absent from both bundles.
- Edge single-account ui-review with BITE_SCREENSHOT_PREFIX=instagram: **passed**
  at 320/390/1280px, selected vegan filter, private post/photo detail, plan preview,
  avatar upload, Profile edit/grid, overflow, navigation targets and no green UI.
  Final output included a Windows WinError 10054 transport cleanup warning;
  browser assertions and process exit code were successful. Screenshots in
  .cache/web-screenshots/instagram-*.png were inspected by the agent.
- Scoped Ruff for scripts/web_smoke.py, Node e2e syntax and git diff --check:
  **passed**. Doc/JSON validation recorded in the checkpoint.
- Full multi-account workflows: **unverified**. One attempt passed registration,
  filters, private photo creation/deletion, planner, pair GPS/streak and shared
  Memories, then hit the obsolete Discover greeting assertion. That assertion
  now verifies the persisted name on Profile after login. The next attempt was
  denied Together requests with ERR_NETWORK_ACCESS_DENIED. No assertion or
  security setting was disabled to obtain a pass.
- Python product/API suite: **not rerun** for this client-only visual change.
  Physical iOS/Android, native GPS, SecureStore, screen readers, native large
  fonts, hardware keyboards and release performance: **not run**.

## Failures and fixes

Initial rendered attempts timed out on a blank page with no JS error; diagnostic
logging was added. A later run rendered the app and revealed that matching tab
text picked an inactive heading after the sidebar moved before the content.
E2E now selects the accessible tab role. Screenshot inspection found flex:1
making the sidebar half the viewport; fixed its width/flex behavior and added a
width assertion. Final single-account review passed after these corrections.

## Known problems / incomplete criteria

Full multi-account acceptance remains unverified because of the recorded network
denials. Physical device and human visual acceptance remain pending. Native
wordmark font rendering must be reviewed on real phones. Food imagery still uses
honest placeholders. Earlier nutrition data, daily-plan persistence/history and
partner avatar-reader decisions remain OPEN and are unrelated to this palette task.

## Integration notes and next agent instructions

Open http://localhost:8081 and reload to inspect the running development app.
Use scripts/run-local.ps1 if it is stopped. User photos are not recolored.
For single-account review, export the test bundle then run scripts/web_smoke.py
with BITE_WEB_SUITE=ui-review and BITE_SCREENSHOT_PREFIX=instagram. Clear Expo cache
when returning to the normal bundle/API. Keep old checkpoint history and pending
UI-REFRESH decisions. Do not merge, push, deploy or mark an Issue Done.

## Security/privacy notes

Profile grid and tab avatars reuse the authenticated media/client APIs. No public
feed, follows, Stories, likes/comments, DMs, follower counts or notifications were
invented. Private Social and participant-only Memories keep their access policies.
Local font fallbacks add no remote fetch. Tests use disposable synthetic accounts,
images and databases; logs redact fixture passwords.
