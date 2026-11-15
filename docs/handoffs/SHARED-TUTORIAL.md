# SHARED-TUTORIAL Handoff — Interactive first-run tutorial

**Owner:** Anh (leader), shared client UI
**AI agent:** Claude Code
**Branch / PR / Issue:** `feature/tutorial`; direct task assignment by the leader, no Issue number
**Date:** 2026-11-15
**Status:** Implemented, web-verified at 390 px and 1280 px; not merged. Leader asked to land it after the 18/11 pitch freeze.

**Replaces:** Trí's `T04` (static three-card guide). The leader chose the interactive version; T04 is marked replaced on the board.

## What it does

- Close-the-sheet steps use a compact card (header row and body only) so the sheet stays readable; every step is announced once via `AccessibilityInfo.announceForAccessibility` when it changes.
- Starts **only** right after **Create account** succeeds (`app/login.tsx` → `tutorial.begin(user.id)`). Existing accounts never see it unless they replay it.
- **One tap per step, one consistent card.** Everything except the control to tap is dimmed, and only that control takes touches. The card always reads `STOP · x of y`. Reading steps have a **Next** button; every other step advances when the screen reports the real action.
- Stops follow the tab bar: Welcome → Discover → Planner → Feed → Table → Profile → Done (Chat skipped: a new account has nothing there). Each tab stop starts with an explicit "Open <tab>" step.

| Stop | Steps (what is highlighted → what advances) |
|---|---|
| Welcome | Full-screen card → **Start** |
| Discover | Bibi box → Bibi returns dishes · first dish → dish receipt opens · *(in sheet)* Close → receipt closed |
| Planner | Planner tab · Build a plan → builder opens · *(sheet)* Budget → **Next** · *(sheet)* Print plan options → options arrive · *(sheet)* Save on option #1 → plan saved (real data, leader's choice) · saved receipt → **Next** |
| Feed | Feed tab · Ask the campus → composer opens · *(sheet)* Close → closed, no need to post |
| Table | Table tab · Open a table / + → create sheet opens · *(sheet)* Close → closed, no need to publish |
| Profile | Profile tab · ⋯ → options open · *(sheet)* Edit profile · *(sheet)* Bio + Save profile → saved, or **Later**, or sheet closed |
| Done | Full-screen card → **Finish** |

- **Inside sheets:** `BiteSheet` is a native Modal that covers the tab-level overlay, so every guided `BiteSheet` renders its own guide layer (`SheetGuide` context) and wraps its Close button as target `sheet-close`. The dim is lighter inside sheets so the content stays readable.
- **Getting lost:** on the wrong tab the card says "Go back to the X tab" and highlights that tab. If a builder or options sheet is closed mid-step, the card points back at the control that reopens it.
- **Resume:** progress is saved per account on the device (`nthu-bite.tutorial.v1.<userId>`, web `localStorage`, native SecureStore). A reload resumes at the start of the current stop, because sheets and Bibi results do not survive it.
- **Card follows the control** (`placeCard` in `steps.ts`): placed right below the control, or above when there is no room, with an arrow pointing at it; it glides to the next control (280 ms, instant with reduced motion). A control too tall for either side gets the card on its roomier half, without an arrow. The highlight is an amber ring with a soft pulse.
- Card layout: stop chip + `x / y` + small **Skip** link, a segmented progress bar for the stop, title, body, then Next/Later. Welcome and Done show Bibi; Welcome also lists the 5 stops.
- On web, the active target scrolls into view (same approach as `Reveal`). On native the card asks the user to scroll.
- **Skip tutorial** is always visible and asks for confirmation. **Settings → Replay tutorial** restarts from Welcome.

## Files

- New: `apps/client/src/tutorial/steps.ts` (pure rules), `src/tutorial/context.tsx` (context, `TutorialTarget`, `SheetGuide`; no `ui` import, so no require cycle), `src/tutorial/TutorialProvider.tsx` (provider and overlay), `tests/tutorial.test.mjs`.
- Wiring: `app/_layout.tsx`, `app/(tabs)/_layout.tsx`, `app/login.tsx`, `app/settings.tsx`, `app/(tabs)/index.tsx`, `planner.tsx`, `social.tsx`, `profile.tsx`, `src/components/BibiSearch.tsx`, `BiteTabBar.tsx`, `TableLobby.tsx`, `ui.tsx` (`BiteSheet`: optional `guide` prop, default true).
- No API, schema, dependency, route or token changes. `BiteSheet` is a shared primitive: review needed.

## Design notes / gotchas

- `TutorialProvider` must sit **above** `NotificationProvider` and `ThemeProvider`. Both remount their children; below them, `begin()` hit an unmounted instance.
- `complete()` must not call side effects (toast, storage) inside a `setState` updater: React runs updaters during render. That caused the "Cannot update ToastHost while rendering TutorialProvider" error, now fixed.
- "Open <tab>" steps finish from the tab bar press (not an effect), so the tab button must stay the only way through.
- Targets poll their position every 300 ms only while active. Marked `shortcut:` in code.

- Native scroll-to-target: `TutorialTarget` reads `ScrollArea` (moved to `components/scrollArea.ts` to avoid a require cycle) and, after the 250 ms delay, `measureLayout`s into the content view and scrolls to `y - 120` (animated unless reduced motion). No scroll area (tab bar) means no-op.

- Fast Refresh (fixed by BRIEF-TUTORIAL-03, verified in the browser): root cause was the `[userId]` effect cleanup calling `setProgress(null)` while setup skipped the storage read when `started.current === userId` (begin() after userId was set), so a same-user re-run left progress null. Fix: cleanup no longer resets, setup always re-reads (the begin() guard moved into the read callback), and progress is stored with its owner id and exposed only when the owner matches the signed-in user (no cross-user flash).

## Checks actually run (2026-11-15, third pass, after BRIEF-TUTORIAL-01..03)

- `npm run typecheck`: passed. `npm run lint`: 0 errors, 24 warnings (same as before the task). `npm test`: 132/132 passed (11 tutorial tests).
- Browser (bundled Chromium, mobile 360 px, Expo web against a scratch copy of the DB on ports 8001/8082): new account → every step from Welcome to Finish, including Bibi idea chip, dish receipt, plan saved, composer and table sheets closed, bio saved. Reload + sign in resumed at the Profile stop start. Console: 0 errors. Storage ended at `done`.
- Browser, desktop 1280 px, after the briefs: full flow Welcome → Finish (compact close cards, plan saved, Later → Finish). Recovery: Esc out of the plan builder at Budget → card says it closed and points at Build a plan; reopening returns to Budget. Dimmed controls (other tabs, sheet ✕ on non-close steps) reject clicks. Settings → Replay restarts at Welcome. Fast Refresh (editing `steps.ts` twice) kept the overlay. Console: 0 errors from the tutorial (2 avatar-image 404s from the scratch DB copy, which has no media).
- Found during review and fixed: BRIEF-01 first version caused "Maximum update depth exceeded" (effect depended on the per-render `ScrollArea` value object); it now depends on the stable refs.

## Not verified

- Native iOS/Android (SecureStore path, `measureInWindow` offsets with status bar, Android back button while a step is shown).
- Night theme visuals (the app theme follows Taipei time, not the browser scheme).
- Screen-reader flow: steps are announced when they change, but dimmed content is still reachable by swipe navigation. Not tested on a real VoiceOver/TalkBack device.
- The wrong-tab recovery card is unit-tested only: dimming blocks other tabs in the browser, so it is reachable only via Android back or deep links.
- Native scroll-to-target is implemented but not run on a device.
- `scripts/check_scope.py` was not run.
