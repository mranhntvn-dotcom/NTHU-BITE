# T10 — "Show on map" from a dish

**Why.** The real problem: a user chose a dish (often from Bibi) and now stands in a canteen
full of Chinese signboards. One tap should show where to walk.

## Do
- In the dish sheet (`src/components/DishCard.tsx`), next to the stall line, a button
  "Show on map" when the dish's stall has a `map` position (T06).
- It opens `FloorMap` (T08) for that canteen with `highlightShopId` set, on the right floor,
  with the stall name EN + 中文 and the storefront photo at the top so it can be matched
  with the signboard.
- If the stall has no position: show the floor and the photo only, and the text
  "Not on the map yet — look for 利錚和食" (its Chinese name).

## Don't
Change the dish sheet's other actions.

## Done when
From a Bibi result, two taps show the highlighted stall; checks pass.
Commit: `Dish: show the stall on the canteen map`
