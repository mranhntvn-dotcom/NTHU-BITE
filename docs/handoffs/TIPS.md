# TIPS handoff

First-visit tip bubbles (brief: docs/agent-prompts/BRIEF-TIPS-01.md).

## What changed
- `src/tutorial/tips.ts` (new): 8 tip texts, `nextTip` (none during the tour, none seen, one at a time, sheet rule), seen parse/mark/reset.
- `src/tutorial/TipBubble.tsx` (new): `<Tip id inSheet?>` wraps a control; the bubble prints under it with `accessibilityRole="alert"` text and a 44 pt "Got it".
  Only focused screens request a tip (`useIsFocused`), so hidden tab screens never block.
- `TutorialProvider.tsx` / `context.tsx`: `tip`, `requestTip`, `dismissTip`; `replay` also clears tips.
  Seen list is client-side, per account (`nthu-bite.tips.v1.<id>`), same localStorage/SecureStore mechanism and try/catch as the tour. No API change.
- Hosts (each a wrap only): inbox.tsx (header row, first table chat row), social.tsx (Snap/Ask card), AvatarStudio (category tabs), ConnectionsPanel (search row).

## Deviations (targets live outside the allowed list)
- `tip-log-meal`: wrapped in `src/components/MealJournal.tsx` (button is there), not planner.tsx. It also shows on the Profile journal if that is visited first.
- `tip-join-code`: wrapped in `src/components/TableLobby.tsx` header row (button is there), not together.tsx.
- `tip-quests`: wrapped the quest list in `app/progress.tsx` (QuestTicket list is there).
- Where the control sits in a row, the whole row is wrapped so the bubble prints below the row (bubble is inline, not floating).
- social.tsx wraps the whole Snap/Ask card, not the Snap button alone.

## Checks
- `npx tsc --noEmit`: pass (no output).
- `npx eslint src/tutorial "app/(tabs)" app/progress.tsx`: 0 errors, 8 pre-existing-style warnings.
- `npm test` (with .venv PATH): pass, 0 fail, rerun after the fix below; tutorial-tips.test.mjs included.
- Diff hygiene: ConnectionsPanel.tsx is CRLF; my first edit converted it to LF (303 changed lines). Restored CRLF; diff is now 3+/2- like the other hosts.
- NOT run: manual web check (`make dev`, new account). Needs a human pass: each tip once, gone after "Got it" and reload, 390 px and desktop.

## Risks
- A tip in a sheet (`tip-studio`, `tip-connections`) is allowed even if another sheet is open above it.
- Before the seen list loads no tip shows; after a failed storage read tips may repeat next session.
- "Got it" label and border use `inkOn(palette.amber)` so they stay dark on amber in the dark theme.
