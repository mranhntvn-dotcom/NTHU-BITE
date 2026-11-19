# BRIEF-UIFIX-04 — Small tap targets reach 44 px

**Goal.** On phones several controls are smaller than the 44 px touch target: compact filter chips (32 px tall), Bibi idea chips (30 px), the Ask Bibi send button (36 px), and the "All tables" link (17 px). Enlarge the **tap area only** with `hitSlop`; nothing changes visually.

**Acceptance**
- Each listed control has a visible size unchanged and an effective tap area of at least 44 px tall (visible height + top + bottom hitSlop ≥ 44).
- No layout shift at 390 px or 1280 px.

**Allowed files**
- `apps/client/src/components/ui.tsx` (`BiteChip` only)
- `apps/client/src/components/BibiSearch.tsx`
- `apps/client/src/components/RightNow.tsx`

**Reuse**
- `BiteChip` in `ui.tsx` (search `export function BiteChip`): it already has `hitSlop={{ top: 4, bottom: 4 }}` and `minHeight: compact ? 32 : 40`.
- Bibi idea chips: the two `Pressable` maps over `DESKTOP_IDEAS` / `MOBILE_IDEAS`; send button `accessibilityLabel="Ask Bibi"` (36 px when not wide).
- `RightNow.tsx` "All tables" link (`accessibilityRole="link"`), `hitSlop={8}`.

**Steps**
1. `BiteChip`: `hitSlop` top/bottom = `compact ? 6 : 4`.
2. Bibi idea chip `Pressable`s: add `hitSlop={{ top: 7, bottom: 7 }}`. Send button: `hitSlop={4}`.
3. "All tables" link: `hitSlop={{ top: 14, bottom: 14, left: 8, right: 8 }}`.

**Checks**
- `cd apps/client && npm run typecheck && npm run lint && npm test`

**Stop if** `RightNow.tsx` was already changed by UIFIX-02 in a way that conflicts (only touch the link's `hitSlop`).

**Handoff** `docs/handoffs/UIFIX.md` (append "UIFIX-04").

**Depends on** UIFIX-02 (same file `RightNow.tsx`; run after it).
