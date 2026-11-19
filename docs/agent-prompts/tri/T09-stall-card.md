# T09 — Stall info card ("like Google Maps")

**Why.** Tapping a stall should answer at once: is it this one, is it open, what can I eat,
how much. That decides the meal without leaving the app.

**Data already available.** Shop name EN/中文 (T02 helper), storefront photo
(`SHOP_PHOTOS` in `src/catalogPhotos.ts`), floor and today's hours (`shopHoursLine` in
`MealFinder.tsx`), the stall's dishes (dishes whose name starts with `[English]`), prices.
Rating appears here later (T13): leave a slot for it.

## Do
- `src/map/StallCard.tsx`: bottom sheet opened by `onSelectShop` from the floor map.
  1. Photo (or a neutral placeholder), name EN, **中文 large**, canteen · floor.
  2. "Open now · Today 11:00–14:00" line (or "Hours unknown").
  3. Price range "NT$ 75–120" and the 3 cheapest dishes; tap a dish → existing dish sheet.
  4. Buttons: "All dishes" (filter Discover to this stall), "Start a table here"
     (opens the existing create-table sheet with this canteen preselected, if it accepts that).
- Close with a clear X and by tapping outside; focus returns to the map.

## Don't
New API endpoints (compute from data the screen already loads), new dependencies.

## Done when
Tapping any stall opens a correct card; works at 390/1280 px; checks pass.
Commit: `Map: stall card with hours, prices and dishes`
