# T02 — Show the Chinese stall name everywhere

**Why.** Signboards at NTHU canteens are in Chinese, the app is in English. A user picks a dish
and cannot find the stall. 28 of 40 stalls already carry their Chinese name in the data, as
`"Li Ze Japanese Cuisine · 利錚和食"`, but most rows show only the English part.

**Where.** Shop names come from `GET /food/shops` (`Shop.name`). Dish rows use the `[English]`
prefix only. Canteen names already use the same `"English · 中文"` format.

## Do
- One helper `src/food/stallName.ts`: `stallNames("Li Ze Japanese Cuisine · 利錚和食")`
  → `{ en: "Li Ze Japanese Cuisine", zh: "利錚和食" }`; `zh` is `null` when absent.
- Show `zh` next to or under `en` wherever a stall appears: dish sheet header/vendor line
  (`DishCard.tsx`), stall lists in `MealFinder.tsx` and `VenuePicker.tsx`, dish rows from T01.
  To get `zh` for a dish row, match the dish's `[English]` prefix to the shop list the screen
  already loads; if the screen has no shop list, skip that screen (note it in the PR).
- Use a slightly larger size for `zh` than the English line: users compare it with the signboard.
- `tests/stall-name.test.mjs`: with and without Chinese, extra spaces, multiple `·`.

## Don't
Edit data (the 12 missing names are T06), add a translation library, change the API.

## Done when
Dish sheet for Li Ze shows 利錚和食; a stall without Chinese shows English only; checks pass.
Commit: `Food: show each stall's Chinese name so it matches the signboard`
