# UX-STABILITY briefs

Task: Person 1 stability backlog before the 2026-11-24 progress check (see DECISIONS.md,
"Two-person team, 12-10 freeze"). Owner: shared (leader direct assignment, no Issue).
Branch: `sprint/2026-11-12`. Handoff for every brief: `docs/handoffs/UX-STABILITY.md`
(create from `templates/HANDOFF_TEMPLATE.md` if missing; each brief appends its own section).

Out of scope for all briefs: chat reactions/sharing/group chat, friends-location strip, feed
ranking (need decisions), any API/schema/navigation/token change.

| Brief | Goal | Depends on |
|---|---|---|
| 01 | Lint: zero eslint errors (Node globals in scripts) | none |
| 02 | One demo-journey e2e (day + night, 320/390/1280) replacing club.mjs and avatar-lobby.mjs | none |
| 03 | Fix the UI problems that brief 02 reports | 02 (written after its report) |

---

## BRIEF 01 — eslint errors

**Goal.** `npx eslint .` in `apps/client` reports 0 errors. Today it has 14, all `no-undef`
for Node globals (`Buffer`, `__dirname`) in Node-only scripts:
`e2e/in-process-transport.mjs`, `e2e/social-v2.mjs`, `metro.config.cjs`, `tests/image-policy.test.mjs`.

**Acceptance.** 0 errors; warning count not higher than before (25); no app source (`app/`, `src/`) changed.

**Allowed files.** `apps/client/eslint.config.cjs`, `docs/handoffs/UX-STABILITY.md`.

**Reuse.** The existing flat config in `apps/client/eslint.config.cjs` (keep its blocks and comment).

**Steps.**
1. Run `cd apps/client && npx eslint . 2>&1 | tail -3` and note the counts.
2. Add one config block with `files: ['e2e/**/*.mjs', 'tests/**/*.mjs', '*.cjs']` and inline
   `languageOptions.globals` for the Node globals actually used (`Buffer`, `__dirname`, `process`,
   `require`, `module` as needed), each `'readonly'`. Do not add a dependency (`globals` is only transitive).
3. Re-run eslint; confirm 0 errors.

**Checks.** `cd apps/client && npx eslint . 2>&1 | tail -3`; `npm run lint`.

**Stop if.** An error remains that is not a Node-global `no-undef`; fixing needs a dependency or a rule disabled.

---

## BRIEF 02 — demo-journey e2e

**Goal.** One browser e2e, `apps/client/e2e/demo-journey.mjs`, walks the demo the way the pitch will:
two accounts → Discover/Bibi → Planner → Table (create, second account joins, lobby) → Feed → Chat →
Profile, then checks every tab for horizontal overflow and page errors at 320, 390 and 1280 px in the
**Day** theme and again in the **Night Market** theme, saving screenshots. It replaces
`e2e/club.mjs` (stale: dating, `club-hero-*`, old Feed heading) and `e2e/avatar-lobby.mjs`
(stale: avatar v2, `table-lobby-stage` modal).

**Acceptance.**
- The script follows the current UI; assertions use roles/labels that exist today.
- It never touches removed flows (dating, profile banner, avatar v2).
- Night theme is forced with `context.addInitScript(() => localStorage.setItem('nthu-bite.theme.v1', 'night'))`
  in a second browser context (key from `apps/client/src/theme/ThemeProvider.tsx:15`).
- Results written to `results.json` like the other e2e scripts; screenshots per tab/width/theme.
- Overflow, page errors and failed requests (except `net::ERR_ABORTED`) fail the run.
- `club.mjs` and `avatar-lobby.mjs` are deleted; `docs/RUNNING.md:82` points at `demo-journey.mjs`.

**Allowed files.**
- `apps/client/e2e/demo-journey.mjs` (new)
- `apps/client/e2e/club.mjs` (delete)
- `apps/client/e2e/avatar-lobby.mjs` (delete)
- `docs/RUNNING.md` (only the line that names `club.mjs`)
- `docs/handoffs/UX-STABILITY.md`

**Reuse.**
- Harness: `apps/client/e2e/club.mjs:1-60` (in-process transport, `register`, `call`, `screenshot`, results
  writing) and the width loop `club.mjs:189-212`.
- Current Table labels and flow: `apps/client/e2e/table-profile-acceptance.mjs` (passes 3/3 on 2026-11-12):
  `ticket`, `nextMeal`, "Show the 3D lobby" (line 97), "Refresh tables".
- Read the screens for current labels: `app/(tabs)/index.tsx`, `planner.tsx`, `social.tsx`,
  `together.tsx`, `inbox.tsx`, `profile.tsx`, `src/chat/ChatView.tsx`.

**Steps.**
1. Build the test bundle and confirm the existing harness works:
   `cd apps/client && node e2e/export-test.mjs && BITE_TEST_PYTHON=$(realpath ../../.venv/bin/python) node e2e/table-profile-acceptance.mjs`.
2. Write `demo-journey.mjs` with the journey above. Keep each step small with a `record(...)` line.
   Bibi: assert the response status and that the results area renders (results may be empty if
   the catalog has no match; pick a query that matches a dish fetched from `GET /food/dishes`).
3. Add the overflow loop for tabs Discover, Planner, Feed, Table, Chat (inbox), Profile at 320/390/1280,
   first Day, then Night (new context, same accounts by logging in again or by reusing the token as the
   app expects; read `src/api` to see how login state is stored on web).
4. Run it until it passes or until only real UI bugs remain (see Stop if).
5. Delete the two stale scripts; update `docs/RUNNING.md:82`.
6. Write the handoff section: steps covered, actual run output, and a **UI findings** list
   (tab, width, theme, what is wrong, screenshot path) for brief 03.

**Checks.**
- `cd apps/client && node e2e/export-test.mjs`
- `BITE_TEST_PYTHON=$(realpath ../../.venv/bin/python) node e2e/demo-journey.mjs`
- `BITE_TEST_PYTHON=$(realpath ../../.venv/bin/python) node e2e/table-profile-acceptance.mjs` (still 3/3)
- `npx eslint e2e/demo-journey.mjs`

**Stop if.**
- A step can only pass by changing app code (layout bug, missing label, Night colors unreadable).
  Do **not** change app code: keep the assertion, record the finding with a screenshot, and report.
  If one bug blocks the rest of the journey, you may mark that single assertion with a
  `// KNOWN-UI-BUG(03): ...` comment that records instead of throwing, so the remaining steps run.
- The harness itself fails (export, Python bridge) for reasons unrelated to your script.
- A flow in the journey no longer exists in the UI.

---

## BRIEF 03 — UI fixes from brief 02

Written by the lead after brief 02 reports its UI findings.
