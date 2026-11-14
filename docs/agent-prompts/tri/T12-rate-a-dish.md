# T12 — Rate a dish you ate

**Why.** The natural moment to rate is right after logging a meal; asking anywhere else
gets few and less honest ratings.

**API.** T11: `GET/PUT/DELETE /food/dishes/{id}/rating`; 403 when the meal was not logged.

## Do
- `src/components/StarRating.tsx`: 5 stars, tap to set, tap the same star again to clear.
  Each star is a button with label "Rate 3 of 5 stars"; selected state announced.
- After "I ate this · log a meal" succeeds (`MealJournal.tsx` / dish sheet), show
  "How was it?" with `StarRating` in the same sheet. Saving shows a short confirmation.
- In the dish sheet (`DishCard.tsx`): if the user logged this dish, show their stars (editable);
  if not, show nothing (do not tease a disabled control).
- API calls in `src/api/` next to the other food calls, typed.

## Don't
Ratings without a logged meal, new dependencies.

## Done when
Log a meal → rate → reopen dish → stars kept; change and clear work; checks pass.
Commit: `Dish: rate a meal right after logging it`
