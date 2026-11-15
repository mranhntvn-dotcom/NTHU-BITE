# Trí's task board — UX, canteen map, ratings

Owner: **Trí**. Reviewer and merger: **Anh**. One task = one branch = one PR. Give an agent
(Antigravity) **one task file at a time**, never the whole board.

How to start any task with an agent:

> Read `AGENTS.md`, then `docs/agent-prompts/tri/<TASK>.md`. Do only that task, only in its
> allowed paths. Run the checks it lists and report the real results. Do not commit; I will.

You commit yourself (with your own GitHub email) after reading and understanding the diff.
You must be able to explain every line in Q&A.

## Order and deadlines

| ID | Task | Kind | Depends on | Due |
|---|---|---|---|---|
| T00 | Test the app yourself, log bugs | human, repeat weekly | — | start 15/11 |
| T01 | Dish rows readable on a phone | client | — | 17/11 |
| T02 | Show the Chinese stall name everywhere | client | — | 17/11 |
| T03 | Label the Table header buttons | client | — | 17/11 |
| ~~T04~~ | ~~First-run guide (3 steps)~~ — **replaced** by Anh's interactive tutorial (`docs/handoffs/SHARED-TUTORIAL.md`); do not build | — | — | — |
| — | **Pitch freeze 18/11, First Pitch 23–24/11** | | | |
| T05 | Canteen field survey | human | — | 28/11 |
| T06 | Stall Chinese names + map positions in venue data | backend + data | T05 | 30/11 |
| T07 | Campus map on Discover | client | T06 | 2/12 |
| T08 | Canteen floor map | client | T06 | 3/12 |
| T09 | Stall info card | client | T08 | 4/12 |
| T10 | "Show on map" from a dish | client | T08 | 5/12 |
| T11 | Ratings backend | backend | Anh approves `DECISIONS.md` entry | 6/12 |
| T12 | Rate a dish you ate | client | T11 | 8/12 |
| T13 | Show ratings in lists and stall card | client | T11 | 9/12 |
| — | **Feature freeze 10/12, Final 27/12** | | | |

Bugs found in T00 become their own small task: copy `BUG-TEMPLATE.md`.

## Rules for every task

- English for all UI text and docs. House components only (`src/components/ui.tsx`, `tokens.ts`).
- No new dependencies, no new routes in `app/`, no design-token changes, unless the task says so.
- Checks before commit: client `cd apps/client && npm run typecheck && npm run lint && npm test`;
  backend `cd backend && ../.venv/bin/python -m pytest -q` (Windows: your own venv).
- Commit message: `Area: what changed` (e.g. `Discover: dish name stays readable on phones`).
- Work at 390 px wide (phone) first, then check 1280 px, Day and Night themes.
