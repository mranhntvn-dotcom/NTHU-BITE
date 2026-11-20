# Discover: Grouped Filter Bar Refactoring

## Task Summary
Refactored the Discover page filter bar in NTHU BITE so that dish types, mood/budget filters, and the sort/filter trigger are visually grouped into distinct clusters instead of sitting in one flat, undifferentiated row.

## Implementation Details
- **Cluster 1 (Category)**: `All`, `Rice`, `Noodles`, `Soup`.
- **Divider**: Subtle vertical divider matching the theme border token (`colors.border`, 1px wide, ~20px height on desktop, ~18px on mobile, centered vertically, subtle opacity).
- **Cluster 2 (Mood & Budget)**: `Light`, `Comfort`, `Up to NT$ 100`.
- **Utility Trigger**: `Filters · Sort` pushed to the far right edge of the filter bar using `justifyContent: 'space-between'` on the parent flex container, perfectly aligned with the right edge of column 3 of the 3-column dish grid.
- **Mobile Viewport**: Preserved horizontal `ScrollView` with compact chips, separated by vertical dividers between Category, Mood/Budget, and the `Filters · Sort` utility trigger.
- **Theme Support**: Compatible with both Day ("Receipt") and Night ("Night Market") themes.

## Files Touched
- `apps/client/app/(tabs)/index.tsx`: Split flat `categories` into `dishCategories` and `moodCategories`, wrapped chips in clustered flex containers with vertical dividers, and pushed `Filters · Sort` to the right edge.

## Verification & Checks
- `npm run typecheck`: Passed (0 errors).
- `npm run lint`: Passed (0 errors, 27 pre-existing upstream warnings).
- `npm test`: Passed (144 / 144 unit tests passing).
- `python scripts/check_scope.py --owner food --base origin/main`: Passed.
- Visual inspection via Playwright screenshots:
  - Desktop 1440px & 1366px (Night): Verified clean 1-row layout with right-aligned `Filters · Sort`.
  - Desktop 1366px (Day): Verified clean contrast, theme tokens, and grid alignment.
  - Mobile 390px (Night & Day): Verified horizontal scroll with compact clustered pills and dividers.
