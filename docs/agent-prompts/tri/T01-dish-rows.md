# T01 — Dish rows readable on a phone

**Why.** At 390 px the Bibi result rows show only `[Li Ze Japan…` and cut the dish name. A tester
cannot tell dishes apart, so they ask us (−3% each, Working Demo).

**Where.** Dish names are stored as `"[Stall] Dish"`. Rows: `src/components/BibiSearch.tsx`
(result list), `src/components/DishCard.tsx`, Discover "Today's menu" in `app/(tabs)/index.tsx`.
A helper already strips the prefix: `plain()` in `BibiSearch.tsx` / `MealFinder.tsx`.

## Do
- In each dish row: **line 1 = dish name** without the `[Stall]` prefix (max 2 lines),
  **line 2 = stall · canteen** in the small style.
- Move the prefix-splitting into one shared helper (e.g. `src/food/dishName.ts`:
  `splitDishName("[Li Ze] Ramen") → { stall: "Li Ze", dish: "Ramen" }`) and use it everywhere
  the rows above need it. Keep the accessibility label with the full name.
- Test the helper in `tests/dish-name.test.mjs` (with prefix, without prefix, odd brackets).

## Don't
Change dish data, the API, or the dish detail sheet layout.

## Done when
At 390 px each Bibi result shows a distinct dish name; same at 1280 px; Day and Night; checks pass.
Commit: `Discover: dish name leads each row, stall moves to the second line`
