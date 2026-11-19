# T00 — Test the app yourself and log bugs (human, weekly)

**Why.** Judges and a random student use the app alone. Every bug they hit costs Working Demo
(−3% per intervention, First Pitch) and Robustness (10%, Final).

## Once
1. `git config user.email "<the email on your GitHub account>"` (otherwise commits do not count).
2. Run the app (`docs/RUNNING.md`). Create two accounts on your machine (A and B).

## Every week (about 1 hour)
Walk through this list on a phone width (390 px) and on a real phone. For each step, note what
you expected and what happened.

1. Register, sign out, sign in.
2. Discover: search a dish, filter by price and diet, ask Bibi a question, open a dish.
3. Planner: build a plan for a date and budget, save it, see it in the calendar.
4. Log a meal from a dish.
5. Feed: post with a photo, a question, a poll; like, comment, vote with account B.
6. Profile: change avatar and bio.
7. Table: create a table at a canteen, join it with B, chat, suggest a dish, leave/cancel.
8. Notifications: B receives the invite and messages.
9. Switch Day/Night theme, then repeat any screen that looked wrong.

## Output
For each problem, create `docs/agent-prompts/tri/bugs/BUG-<short-name>.md` from
`BUG-TEMPLATE.md`, then give that file to the agent. One bug = one branch = one commit (or a few).
