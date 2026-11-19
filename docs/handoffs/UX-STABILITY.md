# UX-STABILITY handoff

## BRIEF 01 - eslint errors

- Changed `apps/client/eslint.config.cjs`: added a block for `e2e/**/*.mjs`, `tests/**/*.mjs`, `*.cjs` declaring Node globals (`Buffer`, `__dirname`, `process`, `require`, `module`) as readonly. Also added `artifacts/**` to ignores: the test bundle (`artifacts/web`, produced by `e2e/export-test.mjs`) otherwise made `npx eslint .` report ~6000 errors from minified JS.
- Result: `npx eslint .` 0 errors, 25 warnings (24 under `npm run lint`, which lints only `app src`). No app source changed.
- Not run: typecheck, tests (config-only change).

## BRIEF 02 — demo-journey e2e

Files: added `apps/client/e2e/demo-journey.mjs`; deleted `e2e/club.mjs`, `e2e/avatar-lobby.mjs` (staged by `git rm`); `docs/RUNNING.md` line naming `club.mjs` now names `demo-journey.mjs`.

Steps covered, per theme (Day, then Night via `nthu-bite.theme.v1=night` init script in a fresh context with its own disposable DB): register two accounts; Bibi search (status 200, results area renders); Planner renders; Table (party created via API, guest joins in UI, lobby opens, host sees 2 of 2 seats); Feed post visible; Chat (table conversation message delivered); Profile hero; overflow sweep of all six tabs at 320/390/1280 with screenshots. Page errors, failed requests (except ERR_ABORTED) and overflow fail the run.

Notes: on widths under 1000 px Chat is the header Chat button, not a tab (tab only on the desktop rail), so the script uses the button there. `BITE_TEST_PYTHON` must not use `realpath` (it resolves to system Python without alembic); use `$PWD/../../.venv/bin/python`.

Results (actual): `node e2e/export-test.mjs` ok; `node e2e/demo-journey.mjs` all 16 checks PASS, no errors, no overflow; `node e2e/table-profile-acceptance.mjs` 3/3 PASS; `npx eslint e2e/demo-journey.mjs` clean. Output: `.cache/demo-journey/browser/` (results.json, screenshots `{day|night}-{tab}-{width}.png`). Night screenshot spot-checked (night-feed-390): theme applied, readable.

UI findings for brief 03: none (no overflow or page error at any tab/width/theme). Not checked: contrast beyond the single spot-check, native devices, the dish-logging and photobooth flows (out of this journey).
