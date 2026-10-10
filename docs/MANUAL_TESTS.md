# Manual test record

Status: NOT RUN. No installed Expo runtime, browser automation or physical phone
was available for this session. Source-written UI is not evidence of UI success.

After installing dependencies and starting both servers:

- Register a synthetic account; invalid/duplicate data should show helpful errors.
- Login; visit all five tabs at narrow phone width and a browser width.
- Discover empty catalog should explain absence of food data; no invented campus names.
- Import a supplied validated catalog; verify search, canteen/diet/price filters,
  pagination, explicit demo labels/provenance and unavailable dishes excluded.
- Planner: exact budget boundary, 1..3 meals, preferences, no-match and malformed amount.
  Verify displayed prices/totals match the backend response.
- Profile update changes only this account; sign out revokes this session.
- Restore native session after restart; browser refresh requires sign-in again.
- Stop/restart backend; loading/error/retry work; token is retained on network failure.
- Test keyboard layouts, scrolling, screen reader labels and >=48pt controls.
- Test session expiry/logout while requests are pending; stale responses must not
  expose an old profile or discard a newer login.
- Verify Social/Together clearly unavailable; no fabricated sessions, counters or photos.
- Repeat with two synthetic users and a compatible Expo Go device on a private LAN.

Record date, platform/device, commit/checkpoint and actual observations here.
Premium palette/icons and Social/Together policy choices still require owner decisions.
