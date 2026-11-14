# T11 — Ratings backend

**Approval first.** This adds a table, a migration and endpoints (shared schema and API).
Before coding, Anh adds a dated entry to `DECISIONS.md` ("Dish ratings") approving the rules
below. If any rule changes, stop and ask.

**Why.** Ratings help users pick and give Bibi a future signal. Rules that keep them honest
(and are good Q&A answers): you can rate only a dish **you logged as eaten**; one rating per
user per dish, editable; nobody sees who gave which rating.

## Rules
- `stars` integer 1–5. No text comments (no moderation work).
- Allowed only if the user has a non-deleted `MealLog` (`backend/app/modules/club/models.py`)
  for that `dish_id`; else 403 "Log this dish as a meal before rating it".
- Aggregates: `rating_avg` (1 decimal) and `rating_count`; shown only when `rating_count ≥ 3`
  (else null), so one person cannot be identified.

## Do
1. Model `DishRating(user_id, dish_id, stars, created_at, updated_at)`, PK `(user_id, dish_id)`,
   check `stars BETWEEN 1 AND 5`, in the food module. Migration `v0020_dish_ratings.py` following
   the existing ones in `backend/migrations/versions/`; bump the schema version wherever
   `v0019` is referenced (search for `0019`).
2. Endpoints in the food router:
   - `PUT /food/dishes/{id}/rating` body `{"stars": 4}` → `{"stars": 4, "rating_avg", "rating_count"}`
   - `DELETE /food/dishes/{id}/rating`
   - `GET /food/dishes/{id}/rating` → own stars (or null) + aggregates.
3. Add `rating_avg`, `rating_count` (nullable) to the dish responses already returned to the
   client, computed in one grouped query (no N+1).
4. Tests: rate after logging; 403 without a log; 422 for 0/6/"x"; update overwrites; delete;
   aggregates hidden below 3; another user cannot see who rated; unknown dish 404.
5. `docs/API.md`, `docs/SCHEMA.md`, client types in `apps/client/src/api/types.ts`.

## Done when
Full backend suite passes; migration upgrades a copy of a real `bite.db` without data loss.
Commit: `Food: dish ratings for meals you logged`
