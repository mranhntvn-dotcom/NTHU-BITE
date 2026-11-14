# T13 — Show ratings in lists and the stall card

**Why.** Ratings are only useful where people choose: dish rows and the stall card.

**Data.** `rating_avg`, `rating_count` on dishes (T11); null when fewer than 3 ratings.

## Do
- Dish rows (T01 layout) and the dish sheet: "★ 4.3 (12)" in the small line when not null;
  nothing when null (no "No ratings" noise).
- Stall card (T09): stall average = mean of its rated dishes weighted by count, shown as
  "★ 4.1 · 37 ratings"; pure helper `stallRating(dishes)` with a test.
- Discover sort menu ("Filters · Sort"): add "Top rated" only if the existing sort control
  supports another option without layout changes; otherwise skip and say so in the PR.

## Done when
Seed three accounts that logged and rated a dish → its rows show the average; checks pass.
Commit: `Food: show dish and stall ratings where people choose`
