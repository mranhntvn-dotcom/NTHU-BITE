# Manual and rendered test record

Human acceptance/physical device testing: NOT RUN.
Automated browser testing: recorded separately below; not equivalent to a phone.

## FRIENDS-SOCIAL — 2026-10-11

Updated the three-account rendered workflow for code/QR → request → explicit
acceptance → friend picker → Together/album, plus the new post-options menu.
The new run was denied loading its web JS on localhost with
ERR_NETWORK_ACCESS_DENIED; escalation produced the same failure. No new rendered
acceptance claim, no physical QR scan, and no device verification.

After stopping the old backend and applying 0005, manually verify:

1. Two accounts exchange code/QR; received request requires acceptance; crossed
   requests or reciprocal follows do not become friendship.
2. Private/Friends/Community posting and later audience change; follower sees
   Community only; unrelated logged-in account sees Community; stranger cannot
   read Friends images by direct URL. Profile still shows only own posts.
3. Friend picker → invite → accept → both confirm → both view/contribute album.
   Another friend of either participant cannot see this album.
4. Unfriend/block revokes Friends/album access; pending sessions remain cancellable.
   Block removes both follows. Unblock does not restore connections; accepting a
   fresh request restores album access for original participants.
5. 320/390/1280px, long Vietnamese/Chinese names, keyboard navigation, empty/error/
   retry states, QR scan/copy/paste on real phones and native image pickers.

## 2026-10-11 — apple-design UI and own-avatar automation

A separate single-account Edge review against disposable FastAPI/SQLite passed
the 320/390/1280px UI, plan preview, private post/full-photo, own-avatar upload and
Profile edit. Screenshots are in .cache/web-screenshots/apple-*.png; selected
screens were inspected. A photo dimension event mismatch was found, fixed using
Image.getSize, and rechecked. This review does not cover saved day/nutrition,
partner-avatar permissions, two-account Together/Memories or a real phone.
The full multi-account suite still had sandbox-denied API requests and is unverified.

## 2026-10-10 — Edge automation, disposable real API

Core run passed with three synthetic accounts at 320/390/1280 widths:
registration/login/logout/refresh, Discover filters/reset/no-match, budget plans,
private dish-linked photo posts and deletion, partner invitation/accept/GPS
confirmation, streak credit, participant shared memories, outsider-empty views
and profile edits. Browser GPS readings were simulated, not real device evidence.
Synthetic screenshots were inspected under .cache/web-screenshots.

Expanded tests added tab-label bounds, API failure/retry, GPS permission denial/
manual fallback and denied-font fallback. Earlier expanded interactions completed
but an uncaught denied-font error failed the final assertion. BiteIcon handles
font loading errors now. Latest complete rerun was denied on health/registration
requests by sandbox ERR_NETWORK_ACCESS_DENIED and remains unverified. Failed logs
are in docs/checkpoints/MVP-WEB.json; no assertion was removed to manufacture a pass.

## Human device rehearsal still required

- Use two registered synthetic accounts on a trusted LAN; verify all five tabs.
- Check narrow widths, long names/captions, 200% fonts, screen reader labels,
  keyboard avoidance, scrolling, notches and tab touch targets.
- Check native photo picker permissions/formats, preview, private photo loading,
  owner deletion and nonparticipant memory access.
- Native SecureStore restore/expiry/offline retry/logout need real device evidence.
- Native foreground GPS requires an installed SDK-matched expo-location adapter.
  Test denied permissions, inaccurate/stale readings, distance boundaries and
  labeled manual fallback; browser GPS on insecure LAN HTTP may be unavailable.
- Confirm together from both devices; retry submits and verify one credit/session.
- Check recovery flow on controlled disposable server times; never use client
  clocks or edit the working DB to create a demonstration.
- Rerun the expanded Edge gate in a normal terminal when local socket access works.
- Rehearse server outage/recovery and record release performance on actual hardware.

Record date, checkpoint, platform/device, steps and observed results here. Broad
Social sharing/moderation and memory editing/deletion remain outside approved scope.

## UI-INSTAGRAM human review

- Review the no-green white/black appearance at 320/390/1280px; user photos keep
  their original colors. Inspect the Explore grid, Social feed and Profile grid.
- On a real phone, check script/system font fallback, bottom safe area, keyboard,
  native text scaling and avatar/photo selection.
- Use a keyboard to navigate all tabs and modal controls; confirm visible focus,
  Escape/back dismissal and selected tab feedback.
- Retest expanded multi-account workflows in a normal terminal; the latest full
  run was denied network access. Do not infer a full pass from single-account UI.
- Approve the actual visual result before integration. Native/device and human
  acceptance checks are not marked passed by this task.
