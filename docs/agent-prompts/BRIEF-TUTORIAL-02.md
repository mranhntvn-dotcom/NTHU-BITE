# BRIEF-TUTORIAL-02 — Compact close cards and screen-reader announcements

**Task ID:** SHARED-TUTORIAL · **Branch:** `feature/tutorial` (dirty with this task's work: do not stash, switch or reset).

## Goal

1. The "Tap ✕ to continue" steps inside sheets (`dish-close`, `feed-close`, `table-close`) currently show a full card (~190 px) right under the ✕ button, which hides the sheet content the user should look at. Make those cards compact.
2. Screen-reader users get each step announced when it changes.

## Acceptance

- Steps with `compact: true` render a compact card: one header row (stop chip, `x / y`, Skip link) and the body text only. No title, no progress bar. All other steps look exactly as now.
- `dish-close`, `feed-close`, `table-close` are `compact: true`. Their body text stays as it is now.
- When the current step changes (and on first show), the guide calls `AccessibilityInfo.announceForAccessibility(`${title}. ${body}`)` once, where body is the same `cardBody(...)` text shown. Only the instance that is actually shown announces (not both the tab-level and the sheet-level `Guide`).
- The card container gets `accessibilityRole="alert"` is NOT wanted; keep `accessibilityLiveRegion="polite"`, and add `accessibilityLabel` = "Tutorial: <title>" on the card.
- Unit test proves exactly those three steps are compact and that every compact step is a `sheet` step whose target is `sheet-close`.

## Allowed files

- `apps/client/src/tutorial/steps.ts`
- `apps/client/src/tutorial/TutorialProvider.tsx`
- `apps/client/tests/tutorial.test.mjs`

## Reuse

- `TutorialStep` type and `STEPS`: `apps/client/src/tutorial/steps.ts` (add an optional `compact?: boolean`).
- `Guide` render in `TutorialProvider.tsx` (header row, segmented bar, title/body block). Keep `placeCard` usage unchanged; the measured `cardHeight` already adapts placement.
- `AccessibilityInfo` from `react-native`.

## Steps

1. Add `compact?: boolean` to `TutorialStep`, set it on the three close steps.
2. In `Guide`, when `step.compact`: skip the title and the progress bar; keep header row and body. Keep the title as `accessibilityLabel` on the card so it is not lost.
3. Add an effect in `Guide` keyed on `[shown, progress, tab, sheetOpen]` that announces when `shown` is true. Use a ref to avoid announcing the same text twice in a row.
4. Add the unit test described in Acceptance.

## Checks

```bash
cd apps/client && npx tsc --noEmit && npx eslint src/tutorial && node --test tests/*.test.mjs
```

## Stop if

- Lint flags a hooks rule you can only silence with a disable comment (report it instead).

## Handoff

Add a line under "What it does" in `docs/handoffs/SHARED-TUTORIAL.md` for compact close cards and announcements; move "Screen-reader flow" in Not verified to say steps are announced, but dimmed content is still reachable by swipe navigation.

## Depends on

None (does not touch BRIEF-01 files).
