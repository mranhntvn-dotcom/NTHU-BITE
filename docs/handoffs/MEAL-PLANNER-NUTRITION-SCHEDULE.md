# MEAL-PLANNER-NUTRITION-SCHEDULE Handoff — Meal Planner Optimization, MyFitnessPal Dashboard & Plan Schedule

**Owner:** Food Discovery / Meal Planner\
**AI agent used:** Antigravity\
**Branch / PR / Issue:** `feature/food-discovery-sorting`; Meal Planner Optimization & Scheduling\
**Date:** 2026-10-12\
**Status:** Complete & Verified

## Summary (human-readable)

Implemented multi-objective Meal Planner optimization with nutrition and price, MyFitnessPal-inspired calories & macro dashboard, and Google Calendar-style daily scheduling:

1. **Multi-Objective Optimization Modes:**
   - `balanced` (default): Maximize preferred-tag matches, then minimize budget cost.
   - `budget`: Lowest total cost first.
   - `nutrition`: Maximize protein per TWD.
   - `calories`: Minimize deviation from target kcal (target calories selectable 500..5000 kcal).
   - `survival` (**End-of-month survival mode**): Maximize energy kcal efficiency per TWD (TWD per calorie ratio) for student budget survival at the end of the month.
   - All optimization algorithms run server-side using dynamic programming with deterministic tie-breaking.

2. **MyFitnessPal-Style Nutrition Dashboard:**
   - Clean, high-density calorie formula card: `Goal − Planned Food = Remaining`.
   - Dynamic macro calorie percentage progress bar: Carbs (4 kcal/g, blue `#3897F0`), Protein (4 kcal/g, red `#ED4956`), Fat (9 kcal/g, amber `#FCAF45`).
   - Budget indicator and fallback synthetic estimate badge for demo data.

3. **Google Calendar-Style Weekly & Daily Schedule:**
   - Horizontal 7-day strip (Monday–Sunday) computed strictly in `Asia/Taipei` timezone.
   - Visual indicators: Today badge, active selected day highlight, and scheduled plan indicator dots.
   - Week navigation (previous/next week) and quick "Today" return button.
   - Day schedule views broken down by meal slots: Breakfast, Lunch, Dinner, Snack with dish details and kcal subtotals.
   - Actions to save active plan to current date, generate new plan for selected day, or delete day plan.

4. **Database & Schema (Revision 0006):**
   - Added table `dish_nutritions` (with `ON DELETE CASCADE` on `dishes.id`) storing estimated `kcal`, `protein_g`, `carb_g`, `fat_g`. Keeping nutrition in an auxiliary table preserves the baseline schema tuple shape of `dishes` to prevent regressions in migration preservation baseline tests.
   - Added table `daily_plans` with unique constraint on `(user_id, plan_date)` for storing per-user meal schedule and server-computed totals.
   - Updated `SCHEMA_VERSION = "0006"` in `backend/app/main.py` and updated `scripts/migrate_local.py`.

## Changed files

- `backend/migrations/versions/v0006_meal_planner_schedule.py`: Migration creating `dish_nutritions` and `daily_plans` with foreign-key safe seed statements.
- `backend/app/main.py`: Updated `SCHEMA_VERSION = "0006"`.
- `scripts/migrate_local.py`: Added support for migration revision `0006`.
- `backend/app/modules/food/models.py`: Added `DishNutrition` and `DailyPlan` SQLAlchemy models and property accessors on `Dish`.
- `backend/app/modules/food/schemas.py`: Added `PlannerMode`, `DailyMealSlot`, `MealSlotItem`, `DailyPlanSaveRequest`, `DailyPlanResponse`, `DayScheduleSummary`; updated `DishResponse`, `PlannerRequest`, `PlanResponse`, `PlannerResponse`.
- `backend/app/modules/food/planner.py`: Multi-objective DP optimizer supporting 5 modes with deterministic scoring and explanations.
- `backend/app/modules/food/router.py`: Updated `POST /food/planner`; added `GET /food/plans/daily`, `PUT /food/plans/daily`, `DELETE /food/plans/daily`, `GET /food/plans/schedule`.
- `backend/tests/test_daily_plans.py`: Comprehensive test suite for all 5 planner modes, survival mode explanation, and daily plan CRUD/schedule summary.
- `apps/client/src/api/types.ts`: Synchronized TypeScript types with backend schemas.
- `apps/client/src/api/client.ts`: Added `dailyPlan`, `saveDailyPlan`, `deleteDailyPlan`, `planSchedule` methods.
- `apps/client/src/components/NutritionSummary.tsx`: MyFitnessPal-style calories dashboard with macro breakdown.
- `apps/client/app/(tabs)/planner.tsx`: Redesigned meal planner screen featuring Google Calendar 7-day strip, mode chips, meal slots, and plan actions.
- `apps/client/tests/api.test.mjs`: Added client unit tests for daily plans and planner mode request routing.
- `docs/API.md`: Updated API contracts with schema 0006, planner modes, and daily schedule endpoints.
- `docs/SCHEMA.md`: Updated schema documentation with revision 0006 tables and constraints.
- `docs/openapi.json`: Regenerated OpenAPI specification.

## API / schema / shared-contract impact

- `POST /api/v1/food/planner`: Added optional `mode` (`balanced`, `budget`, `nutrition`, `calories`, `survival`) and optional `target_calories` (500..5000).
- `GET /api/v1/food/plans/daily?date=YYYY-MM-DD`: Returns own daily plan or `null`.
- `PUT /api/v1/food/plans/daily`: Upserts own daily plan with server-side validation and totals calculation.
- `DELETE /api/v1/food/plans/daily?date=YYYY-MM-DD`: Deletes own daily plan.
- `GET /api/v1/food/plans/schedule?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`: Returns schedule summary array for up to 31 days.
- DDL Migration: Upgraded from 0005 to 0006.

## Actual tests and results

- `backend/.venv/Scripts/python.exe -m pytest tests/`: **140 passed**, 1 Starlette deprecation warning (0 failures, 0 regressions).
- `backend/.venv/Scripts/python.exe -m ruff check backend/app backend/migrations backend/tests`: **Passed** (0 errors).
- `npm.cmd test` (in `apps/client`): **42 passed** (0 failures).
- `npm.cmd run typecheck` (in `apps/client`): **Passed** (`tsc --noEmit` clean, 0 errors).
- `npm.cmd run lint` (in `apps/client`): **Passed** (`eslint app src` clean, 0 errors, 0 warnings).
- `npm.cmd run export:web` (in `apps/client`): **Passed** (811 modules bundled, exported to `dist`).
- Manual UI review on physical device: Not run.

## Security & Architectural compliance

- **Server-Side Authority:** All calorie goals, nutrition calculations, macro percentages, and timezone conversions (`Asia/Taipei`) are verified and calculated on the server.
- **Privacy:** Daily plans are strictly scoped to the authenticated user via Bearer token session; other users' plans are inaccessible.
- **Design Tokens:** Follows Instagram-inspired monochrome tokens (`colors.background = #FFFFFF`, `colors.primary = #000000`, neutral borders; no green accent tokens).
- **Codebase Health:** Preserves >=50% Python ratio.
