# SHARED-TEAM-PLAN-E2E-2026-11-12 Handoff — two-person plan, Table e2e repair

**Owner:** leader (direct assignment in a Claude Code conversation, no Issue)
**AI agent used:** Claude Code. Codex works on [VISION-FEWSHOT](VISION-FEWSHOT.md) in parallel (branch `agent/vision-fewshot`).
**Branch:** `agent/e2e-decisions` from `sprint/2026-11-12` (`d3bdaba`), not pushed
**Date:** 2026-11-12
**Status:** Ready for Review

## Summary

- `DECISIONS.md`: new entry "Two-person team, 12-10 freeze and BITE Vision as the spearhead".
  `docs/ROADMAP.md` points to it. `docs/ownership.json` is unchanged; reassigning the
  withdrawn member's areas is a separate leader change.
- `apps/client/e2e/table-profile-acceptance.mjs` now follows the redesigned Table and Feed:
  - venue chips drop the `[DEMO]` prefix;
  - ticket and next-meal labels now include place and time;
  - the 3D lobby loads on demand ("Show the 3D lobby");
  - "Past" replaces "Past and cancelled" and "For you" replaces "Community".
  The test's checks are the same as before.

## How to run browser e2e (not obvious)

The bundle must point at the test API, and the bridge needs the Python environment that has the backend packages:

```bash
cd apps/client
node e2e/export-test.mjs            # export with EXPO_PUBLIC_API_URL=http://127.0.0.1:8765/api/v1
BITE_TEST_PYTHON=$(realpath ../../.venv/bin/python) node e2e/table-profile-acceptance.mjs
```

A plain `expo export` targets `localhost:8000`, so every register step times out.

## Checks actually run

- `e2e/table-profile-acceptance.mjs`: **3/3 PASS** (Chromium, 390 px; empty state also at 320 px).
- `e2e/avatar-lobby.mjs`: **fails** at step 1. It expects avatar v2 (`bite_avatar_v2`,
  `nthu_hoodie`), which the in-progress avatar v3 replaced. Not changed. It should be
  rewritten when avatar v3 lands.
- `e2e/club.mjs`: **fails** at Discover ("Local catalog search"). It covers every tab,
  including the removed dating flow. Not changed. Proposal: rewrite it as the single demo-journey
  e2e after the real catalog import.
- Other e2e files and `make test` were not run.

## UI fixes (second step, same day)

`apps/client/src/components/TableLobby.tsx` (Together screen, shared UI; the Together owner should review):
- The empty state no longer repeats "Open a table". Its text points to the header button
  ("Tap + to open one" on phones, "Open one above" on desktop).
- New "Refresh tables" icon button in the header. It reloads the list and the next-meal pass.
  The e2e now clicks it, and it checks the empty Table screen at 320 px for overflow.

After both steps: `table-profile-acceptance.mjs` **3/3 PASS**; `tsc --noEmit` clean; eslint on
`TableLobby.tsx` reports the same 3 warnings it had before the change.
