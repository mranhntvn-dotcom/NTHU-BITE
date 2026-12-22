# FOOD-FINAL-POLISH Handoff — Planner rotation and dish illustrations

- **Owner** — Food, with a direct leader assignment for the shared dish illustration component
- **AI agent** — Codex
- **Branch** — `feature/food-final-polish`
- **Date** — 2026-12-10
- **Status** — Ready for Review
- **Base** — `9fed435`, the local `origin/main` reference
- **Shared paths** — `apps/client/src/components/DishArt.tsx` and the handoff index, covered by the direct assignment and repository handoff checklist

## Summary

- Planner uses only the account's existing recent-meal history for repeat avoidance. A server-side seed based on the account and Taipei date rotates similarly ranked options, keeping results stable during the day.
- The budget, availability, diet and meal-size rules still apply. Cost saver keeps its cheapest first option, and a recently logged dish remains eligible when the menu is tight. Alternatives also use recency as part of the existing diversity step.
- Catalog dish art uses the existing category illustrations. The detail sheet shows the shop image when available.

## API, schema and dependencies

The changes stay within the existing authenticated Planner route, meal-log data and client artwork.

## Checks

- Planner, taste, daily-plan and cross-feature MVP API tests: 41 passed using a disposable SQLite environment.
- TypeScript typecheck, 156 client unit tests and Expo web export: passed.
- Chromium at 390 px: catalog dish `2363` showed a rice illustration and the details showed the Ginzeng shop reference image.
- Ruff passed for the changed backend modules. Two pre-existing line-length findings remain in `test_planner.py`.
- Native devices, real provider requests and a new full-backend run were outside this focused check.

## Final demo follow-up

- Prepare a scoped on-device dish-recognition demo using Handmade Beef Burger (`2016`, Sandwich Express, Shuimu) as the proposed featured dish. Collect 3–5 reference photos and independently captured evaluation photos, plus similar dishes and unrelated images. Use the existing prototype pipeline and require the unsure fallback for unsupported inputs. Confirm the dish choice and model approvals before enabling this flow.
- For a DeepSeek trial, use `deepseek-flash` in the backend. Keep Bibi's constrained intent and server-authoritative catalog query. For Receipt, use only redacted test receipts, validate the extracted fields and require the user to confirm catalog matches. Provider changes need contract review and approval for paid external requests. [DeepSeek Vision](https://api-docs.deepseek.com/guides/vision/) · [Pricing](https://api-docs.deepseek.com/quick_start/pricing/)
- Start the floor map with Shuimu once positions are surveyed. Existing stall IDs and floor values can anchor the layout. Store normalized positions and point the detail-sheet map action to the surveyed stall on its floor. A stall without a verified position can still show its existing shop image and floor.
- Use the laptop and hotspot for the live flow. Vercel Hobby can serve the Expo export if an online preview is needed. Stateful FastAPI uses SQLite and private local media, so those endpoints need a persistent backend or the laptop. [Expo web publishing](https://docs.expo.dev/guides/publishing-websites/#vercel) · [Vercel runtime filesystem](https://vercel.com/docs/functions/runtimes#file-system-support)

## PR summary

Rotate Planner alternatives using existing meal history and a Taipei-day seed, and render catalog dishes with illustrations while retaining the shop reference image in details. Validate the strict budget objective, narrow-menu fallback, rotation across days, and browser rendering of a previously photographed dish.
