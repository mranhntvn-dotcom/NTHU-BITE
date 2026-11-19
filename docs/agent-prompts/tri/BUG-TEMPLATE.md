# BUG — <short title>

**Found by:** Trí, <date>, <web 390 px / Android / iPhone>, <Day / Night>

## Steps
1. ...
2. ...

## Expected
...

## Actual
... (paste the exact error text; attach a screenshot path)

## For the agent
- Find the root cause first and say which file and line causes it. Fix it once, in the shared
  code if several screens use it.
- Smallest change that fixes it. No refactors, no new dependencies, no API/schema change.
- Add one test if the fix is logic (not pure styling).
- Run `npm run typecheck && npm run lint && npm test` (client) or `pytest` (backend) and report.
- Commit message suggestion: `<Area>: <what no longer goes wrong>`
