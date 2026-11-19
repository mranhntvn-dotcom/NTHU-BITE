# T08 — Canteen floor map

**Why.** After choosing a canteen, the user should see where each stall stands, so they can
walk to it. This is the core of the "which stall is it?" fix.

**Data.** `GET /food/shops?canteen_id=` with `floor` and `map` (T06); `Canteen.floors`.

## Do
- `src/map/FloorMap.tsx` props: `canteenId`, `highlightShopId?`, `onSelectShop(shopId)`.
  - Floor tabs from `Canteen.floors` (start on the highlighted stall's floor, else the first).
  - A 10 × 10 grid box; each stall with `map` is a rounded rectangle at its cell position,
    showing the short English name and 中文 (shrink text, never overflow the box).
  - Highlighted stall: accent fill + thicker border + gentle pulse (respect reduced motion,
    see how `BibiSearch.tsx` checks `AccessibilityInfo.isReduceMotionEnabled`).
  - Stalls without `map`: a list under the map titled "Not on the map yet".
- Use it from the campus map selection (T07) as a sheet or panel on Discover.
- Small pure helper for layout math (`cellToPercent`) with a test.

## Don't
Pan/zoom gestures, new dependencies, new routes.

## Done when
Shuimu 1F/2F show their stalls; highlighting one stall is obvious; works on a phone; checks pass.
Commit: `Map: canteen floor map with stall highlight`
