# SHARED-WEB-FEEDBACK-2026-11-12 Handoff — boxes, receipt dish box, Lunch Board, Table privacy, friends

**Owner:** leader (direct assignment in a Claude Code conversation, no Issue)
**AI agent used:** Claude Code (this work); Codex did banner/dating removal ([SHARED-REMOVE-BANNER-DATING](SHARED-REMOVE-BANNER-DATING.md))
**Branch / PR / Issue:** `agent/claude-task` (Codex's `agent/codex-task` merged in), not pushed
**Date:** 2026-11-12
**Status:** Ready for Review

**Owner scope / base commit:** shared; base `dfd5b99` (sprint/2026-11-12)
**Shared changes and approval links:** [DECISIONS.md, 2026-11-12 web feedback round](../../DECISIONS.md). Touches Social, Together, Food (`DishCard.tsx`, `index.tsx`, `food/interface.py`: `dish_label` only) and shared UI. The Food and Social owners should review.

## Summary

- **Boxes:** `BiteSheet` has a pinned `footer` for main actions, a `scrollKey` that jumps back to the top per step or record, and a receipt header. `Reveal` scrolls new content into view. `toast()` confirms actions on screens and inside sheets, one copy at a time. Table details: confirmations now appear in the footer, under the thumb. Create table: Back/Continue are pinned. Discover filters scroll to the results and toast the match count.
- **Discover dish box** is a receipt (mono lines, nutrition, TOTAL, source).
- **Friends = mutual follow** (already how `are_friends` worked). New: `POST /social/friends/{id}/request`. Accepting a request makes both people follow each other. `DELETE /social/friends/{id}` removes both follows. Pending requests reuse the unused `friendships` table.
- **Table privacy:** Public/Private when opening a table; unique 6-character room code; Join with code; members invite friends. Each tablemate shows Follow / Add friend / Accept friend.
- **Lunch Board feed:** For you / Friends tabs, cursor paging, a new-posts pill (45 s pulse), Snap your tray / Ask the campus, and a Right now strip of open tables and invitations that opens the table. Posts read as receipts: dish line, price, a verdict stamp, then Plan this dish. The Profile Posts tab still holds the user's own posts.
- **Fix:** login refused every server after progression (it checked schema `0017`); now `0019`.

## Follow-up the same day (second feedback round)

- **Bibi:** the local parser refused a whole request over ordinary words, so "chicken rice" or
  "beef noodles" got no results. Leftover plain words now become a name search where every word
  must match. Safety refusals are unchanged. The Gemini answer may not drop the user's words.
  Blank `BIBI_*` settings mean local-only (they used to cause a 500). `.env.example` documents the
  optional Gemini variables. The local catalog has only 6 demo dishes, so many requests honestly
  return nothing. The empty state offers "what's on the menu".
- **Planner:** in Build a plan, the options show first and the sheet scrolls to them. Print is
  pinned in the footer, and saves confirm with a toast.
- **Photos:** the Feed displayed 4:5 captures at 4:3, which cut off the top and bottom of every
  photo; it now shows 4:5. Posts may use a library photo (decision above). The camera box fits one
  screen: a shutter over the viewfinder, a library button, and a crop frame capped by window height.
  Migration 0019 also adds `posts.photo_source`.

- **Bibi and Discover redesign (third round):** Bibi results overflowed the page because `DishCard`
  had `height: 100%`. Bibi is now a chat-style amber hero with receipt-line results that open the shared
  `DishSheet`. Discover was rebuilt to the approved canvas demo (https://claude.ai/artifact/GX2KrcPGKgrNj37J79mkmd):
  - a meal-window greeting;
  - Bibi as the hero;
  - category, budget and filter chips;
  - menu tiles;
  - a side column with open tables, today's quests as a receipt, and the food passport.
  `ClubHero` was removed. Checked on desktop 1280 and phone 390 (Chromium); the Night Market theme was
  not checked; e2e scripts were not run.

- **Table redesign (fourth round):** rebuilt to the approved canvas (https://claude.ai/artifact/2UUXLBxYvXs2ZWdieyxCFa):
  - tickets grouped by meal;
  - a boarding-pass next meal;
  - filter chips;
  - a desktop side-panel lobby with Seats / Invite tabs;
  - a one-screen Open a table with quick starts.

  The last-used canteen is remembered in browser storage only. Checked at 1280 and 390 in Chromium.
  The e2e create steps were updated, but their lobby assertions (`table-lobby-stage`, sheet-only
  lobby) still expect the old modal and **were not run**.

- **Chat (fifth round):**
  - New Inbox screen with three sections: message requests, table chats with a countdown until they
    disappear, and messages.
  - Chat screen redesigned: a header with avatar and status, bubbles grouped by day, request banner
    with Accept / Decline, a warning in the last 30 minutes before a table chat disappears, a closed
    state (410), and a pill composer with a "+" button for share / meal / Bibi.
  - "Message" buttons on profiles and next to tablemates.
  - Backend: table chats are deleted two hours after the meal (lazily, before chat reads and writes),
    and non-friend chats are message requests (`message_requests` table in 0019).
  - Two older tests were changed to the superseding decisions.

- **Chat round 2 (approved canvas https://claude.ai/artifact/FA6J6rKD7BmrgZvLkE6RSJ):**
  - Chat is a tab route (`app/(tabs)/inbox.tsx`). It shows in the desktop rail with an unread count;
    phones reach it from a chat bubble with a badge in the Discover, Planner, Feed and Table headers
    (one shared 20 s poll of `GET /together/conversations/unread`).
  - Desktop is two-pane: the `ChatView` component is embedded beside the list, and `/chat` redirects
    there on wide web.
  - Search, All / Requests / Tables / Unread filters, a "Today at your tables" row
    (`GET /together/people/recent`), and a New message sheet (recent tablemates, friends, people you
    follow, username search).
  - A "New messages" divider from `last_read_id`.
  - Reactions, sharing a table into a chat, and "Keep chatting as a group" are not built yet.

## API / schema impact

Migration **0019** (forward-only, `v0019_tables_feed.py`):
- `meal_parties.visibility`, unique `room_code` (backfilled);
- `party_invites`;
- `posts.verdict`.

`SCHEMA_VERSION` is 0019 in the app, scripts, importer and login. New endpoints are documented in `docs/API.md`: feed, feed/pulse, friends request, join-by-code, invites, plus the new party and post fields. The new notification kinds `table_invite` (target_type `party`) and `friend_accepted` are handled by the client.

## Actual tests and results

- `pytest` (full, after merge and fixes): 583 passed.
- New tests: `test_friend_requests.py` (6), `test_table_privacy.py` (3), `test_lunch_board.py` (4): all pass.
- `npx tsc --noEmit`: pass.
- `npm test`: 121/121 (needs the repo-root `.venv`).
- `eslint .`: 14 errors, all in untouched `e2e/`, `metro.config.cjs` and `tests/image-policy.test.mjs`. No errors in changed files.
- Manual web (Chromium via playwright-cli, 1280×800, local DB copy):
  - create a private table, code shown, invite list;
  - second account joins by code, sees Follow / Add friend;
  - cancel confirmation sits in the footer;
  - receipt dish box;
  - Lunch Board with a verdict post and a poll.

## Known problems / not done

- Not checked on a phone or on narrow widths. Not checked in the Night Market theme. The toast uses ink/paper tokens.
- The Right now strip shows tables, not "which friends are eating where". Showing that would reveal friends' table membership to non-members, a privacy expansion that needs a decision.
- The feed is newest-first (the audience decision keeps order); there is no ranking.
- `scripts/check_scope.py` was not run (shared, cross-owner change by decision).

## Integration notes

- Run `scripts/migrate_local.py` (or `alembic upgrade head`) before starting; the client expects schema 0019.
- Notification `friend_request` now reads "sent you a request to connect" (both private-follow and friend requests use it).

## Security/privacy notes

- Private tables return 404 to anyone who is not a member or invitee. Room codes are 6 characters from a 31-letter alphabet, are unique, and are shown only to members. Joining by code still checks blocks, restrictions and capacity.
- Only friends can be invited, and invites never bypass blocks.
- Existing mutual followers are friends (leader decision). Their Friends-audience posts are visible to each other.
