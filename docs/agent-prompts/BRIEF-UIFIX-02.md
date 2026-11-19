# BRIEF-UIFIX-02 — Table titles are cut off on phones

**Goal.** At 390 px, table titles show as "Lunch at Feng…" (Feed/Discover "Right now" card) and "Lunch at Fengyun ·…" (Table tab ticket). Let the title wrap to two lines so the canteen name is readable.

**Acceptance**
- At 390 px and 820 px, "Lunch at Fengyun · 風雲樓" is fully readable on both cards (two lines allowed, never more).
- Card layout otherwise unchanged; the "Right now" row still scrolls sideways when there are several tables.

**Allowed files**
- `apps/client/src/components/RightNow.tsx`
- `apps/client/src/table/Tickets.tsx`

**Reuse**
- `RightNow.tsx` — the card title is the `<Text numberOfLines={1} …>{p.title}</Text>` (fontSize 18); card width is `width: 220` in the card `style`.
- `Tickets.tsx:83` — title `<Text … numberOfLines={1} …>{party.title}</Text>`.

**Steps**
1. `RightNow.tsx`: title `numberOfLines={2}`; widen the card from `220` to `260`.
2. `Tickets.tsx:83`: title `numberOfLines={2}`.
3. No other changes (fonts, colors, labels stay).

**Checks**
- `cd apps/client && npm run typecheck && npm run lint && npm test`

**Stop if** a test asserts the 220 width or one-line title.

**Handoff** `docs/handoffs/UIFIX.md` (append "UIFIX-02").

**Depends on** none.
