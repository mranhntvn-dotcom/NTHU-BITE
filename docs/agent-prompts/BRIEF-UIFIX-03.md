# BRIEF-UIFIX-03 — One date and price format

**Goal.** The app shows dates as "THU 19 NOV" almost everywhere, but the meal journal shows a raw "2026-11-19". The Profile spend tile shows "0 NT" while the rest of the app writes "NT$ 0". Make both consistent.

**Acceptance**
- Planner → "What you actually ate": "Private journal · Thu, Nov 19. …" (no `YYYY-MM-DD`).
- "Record a meal" sheet: "Record a meal you ate on Thu, Nov 19. …".
- Profile → "Spent this week" shows `NT$ 0` / `NT$ 165` (also in its accessibility label).
- The `date` prop/value itself is unchanged; only the displayed text changes.

**Allowed files**
- `apps/client/src/components/MealJournal.tsx`
- `apps/client/src/profile/ProfileBento.tsx`

**Reuse**
- `dateLabel(date: string)` in `apps/client/src/table/format.ts:5` (returns e.g. "Thu, Nov 19"). Import it; do not write a new formatter.
- Journal texts at `MealJournal.tsx:77` and `:106`.
- Spend value at `ProfileBento.tsx:182`.

**Steps**
1. In `MealJournal.tsx`, display `dateLabel(date)` in the two texts.
2. In `ProfileBento.tsx:182`, change `${n(x)} NT` to `NT$ ${n(x)}` (both branches).

**Checks**
- `cd apps/client && npm run typecheck && npm run lint && npm test`

**Stop if** a test expects the old strings; report which.

**Handoff** `docs/handoffs/UIFIX.md` (append "UIFIX-03").

**Depends on** none.
