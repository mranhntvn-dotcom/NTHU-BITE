# BRIEF-PITCH-LIVE-01 — Live table lobby, 3D join pop-in, live feed counts, tablet portrait

**Task:** PITCH (leader request 2026-11-21: "people must see bots join fast, right on the 3D table"). Branch `feature/demo-polish`. **Owner:** Sonnet implementer. **Do not start dev servers.** Another agent runs them; the lead does the live check.

## Problems seen
1. `apps/client/src/table/TableDetails.tsx:57-65` loads party details and lobby once (and again only on `revision`). When a bot joins, the seat list and the 3D `LobbyStage` stay stale until a manual refresh.
2. Feed like/comment counts only change on manual refresh. Bots react within ~30 s, but the tester cannot see it.
3. Tablet portrait (≈800×1280) uses the phone layout stretched:
   - tip bubbles take only part of the width;
   - Discover's filter row wraps unevenly ("Filters · Sort" drops to its own line).

## Acceptance
1. **Live lobby.**
   - While a table's details are on screen and the app is active (`AppState`), refetch details + lobby every **3 s**. Same pattern as `apps/client/src/chat/ChatView.tsx:121`.
   - Stop when the table is closed or unfocused. `retainData` so nothing flickers.
2. **Join moment.**
   - When a new member appears in the lobby compared to the previous fetch, `LobbyStage` (`src/table/LobbyStage.tsx`) pops their avatar into the seat (scale 0→1 with a small bounce, ~400 ms). The 2D seat list highlights the new row for ~2 s.
   - A small toast/banner "Linh Nguyen joined the table" shows for ~3 s.
   - Respect reduced motion (no bounce, just appear).
   - The first load never animates.
3. **Live feed counts.**
   - While the Feed tab is focused and the app is active, refetch the current feed pages every **10 s** with `retainData`, so like/comment counts update.
   - Do not reorder or jump cards that are already shown. If new posts arrived at the top, show a "New posts · tap to show" pill instead of inserting them while the user is reading.
4. **Tablet portrait (700–899 px wide).**
   - Tip bubbles span the full content width.
   - The Discover filter row keeps chips on one scrollable line with "Filters · Sort" at the end, as on phones.
   - Nothing changes at ≥900 or <700.

## Allowed files
- `apps/client/src/table/TableDetails.tsx`, `apps/client/src/table/LobbyStage.tsx`
- `apps/client/src/table/joinDiff.ts` (new, pure: which member ids are new) + `apps/client/tests/join-diff.test.mjs` (new)
- `apps/client/app/(tabs)/social.tsx`: **only** the refetch timer and the "New posts" pill. Do not touch the card list layout, because another branch rewrites it into masonry columns.
- `apps/client/src/tutorial/TipBubble.tsx` (width only)
- `apps/client/app/(tabs)/index.tsx` (filter row breakpoint only)
- `docs/handoffs/PITCH.md` (new, section "LIVE-01")

## Checks
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/table src/tutorial "app/(tabs)/social.tsx" "app/(tabs)/index.tsx"`
- `cd apps/client && PATH=../../.venv/bin:$PATH npm test`

## Stop if
- `LobbyStage` has no stable per-member key to animate on.
- The 3 s polling would also re-run the 3D scene setup (expensive). Report it, and propose memoising instead of guessing.

## Handoff
`docs/handoffs/PITCH.md` § LIVE-01. **Depends on:** none.
