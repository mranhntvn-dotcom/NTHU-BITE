# T07 — Campus map on Discover

**Why.** Users choose a canteen by place, not by an English name list. A simple 2D campus map
with the three canteens is clearer and looks good in the demo.

**Data.** `Canteen.map` pins from T06 (10 × 10 grid). No map service, no API key, no new
dependency (`react-native-svg` is not installed: draw with `View`s and absolute positioning).

## Do
- `src/map/CampusMap.tsx`: a fixed-ratio box (e.g. 4:3) with a simple illustrated background
  (a PNG in `assets/map/campus.png`, drawn by you or exported from Figma; roads and the three
  buildings are enough) and one pin per canteen at its grid position. Pin = name EN + 中文.
- Tap a pin → `onSelect(canteenId)`.
- On Discover (`app/(tabs)/index.tsx`): a "Map" toggle next to the canteen chips that shows
  the map instead of the chip row; selecting a pin does the same as tapping that canteen chip,
  then opens its floor map (T08) when that exists.
- Canteens without `map` are listed under the map as plain buttons (never hidden).
- Accessibility: each pin is a button with label "Shuimu 水木餐廳, open map".

## Don't
GPS, real map tiles, Google Maps, new routes.

## Done when
Map shows three tappable pins at 390/1280 px, Day/Night; checks pass.
Commit: `Discover: campus map to pick a canteen`
