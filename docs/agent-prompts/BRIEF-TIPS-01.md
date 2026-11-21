# BRIEF-TIPS-01 — First-visit tips for features the tour does not teach

**Task:** TIPS (leader approved 2026-11-20). Branch `feature/demo-polish`. **Owner:** Sonnet implementer.

## Goal
The 5-stop tour stays as it is. Features it never shows get **one small tip bubble the first time** the user opens that place. The tip points at the key control and is dismissed with "Got it". It never shows again for that account on that device.

## Tips (exact English text; target = the control the bubble points at)
| id | Where it appears | Target | Text |
|---|---|---|---|
| `tip-chat` | Chat tab, first open | "+ New message" button | "Message anyone on campus. They accept your first message before you can keep chatting." |
| `tip-table-chat` | Chat tab when a table chat exists, first time | the first table chat row | "Every table has its own chat. It disappears a few hours after the meal." |
| `tip-log-meal` | Planner, first open after the tour | "Log a meal" button | "Ate something? Log it here to keep your streak and earn XP." |
| `tip-snap` | Feed, first open after the tour | "Snap your tray" button | "Snap your tray right after you eat: photo posts earn more XP." |
| `tip-join-code` | Table, first open after the tour | "Join with code" button | "Got a room code from a friend? Join their table here." |
| `tip-studio` | Avatar Studio, first open | the item list / slot tabs | "Pick clothes per slot. Locked items open with quests, levels or the shop." |
| `tip-quests` | Club Pass / quests view, first open | the quest list | "Finish daily quests for coins. Spend them in the shop (cart icon on your profile)." |
| `tip-connections` | Connections panel, first open | the follow/friend controls | "Follow people to see their posts. Friends follow each other." |

If a target does not exist where expected, use the nearest equivalent control and note it in the handoff.

## Acceptance
- Tips never show while the main tour is running (progress is a step index) and never on top of another tip or an open sheet that is not theirs.
- At most one tip on screen at a time.
- Seen state per account. Store it with the same mechanism the tour uses for its progress (read `TutorialProvider.tsx`/`context.tsx` first). If the tour stores progress on the server, keep tips **client-side** (wrapped `AsyncStorage`/`localStorage` access with try/catch). Do not add API fields.
- "Replay tutorial" in Settings also resets the tips.
- Accessible: the bubble has `accessibilityRole="alert"` text and a ≥44 pt "Got it" button. It works at 390 px width and on desktop.
- All text English.

## Allowed files
- `apps/client/src/tutorial/tips.ts` (new: tip definitions + pure seen/next-tip rules)
- `apps/client/src/tutorial/TipBubble.tsx` (new: visual, reuse the tour bubble's style)
- `apps/client/src/tutorial/TutorialProvider.tsx`, `context.tsx` (only to expose `showTip`/reset and reuse target measuring)
- The screens that host a target, **only to wrap the target and trigger the tip**: `app/(tabs)/inbox.tsx`, `planner.tsx`, `social.tsx`, `together.tsx`, `src/avatar/AvatarStudio.tsx`, `src/progress/*` (quests view), `src/components/ConnectionsPanel.tsx`
- `apps/client/tests/tutorial-tips.test.mjs` (new)
- `docs/handoffs/TIPS.md` (new)

## Reuse
- `TutorialTarget` and the tour bubble in `apps/client/src/tutorial/TutorialProvider.tsx`; step rules in `steps.ts` (pure, testable with `node --test`).

## Checks
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/tutorial "app/(tabs)"`
- `cd apps/client && PATH=../../.venv/bin:$PATH npm test`
- Pure-rule tests: seen tips never return; nothing shows during the tour; reset clears all tips.
- Manual web check:
  - Run `make dev`, create a new account, skip the tour, then visit each place once. Each tip appears once and is gone after "Got it" and a reload.
  - Stop the servers and write in the handoff what was seen.

## Stop if
- `social.tsx` has uncommitted changes from another branch in your tree (feed masonry lives on `feature/feed-masonry`; coordinate by keeping your `social.tsx` edit to wrapping the "Snap your tray" button only).
- The tour has no reusable way to measure a target.

## Handoff
`docs/handoffs/TIPS.md`. **Depends on:** BRIEF-QUEST-02 (cart icon text references the shop). Run after QUEST-02.
