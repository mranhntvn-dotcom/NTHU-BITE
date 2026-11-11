# SHARED-CLUB — Local Club implementation and UI refresh

- **Owner:** Coordinated Food / Social / Together / shared direct assignment
- **AI agent:** Codex, with bounded implementation and independent review agents
- **Branch:** `feature/accounts-together-reform` (preexisting mixed workspace)
- **Date:** 2026-11-08
- **Status:** Local implementation ready for review; external/native criteria remain open
- **Base commit:** `46b1f79`; scope checks use `origin/main` without exemptions.

## Summary

Continue the partially implemented [Club contract](../features/SHARED-CLUB.md)
and [plan](../plans/2026-11-08-club.md) under the user's direct request
to implement the plans, refresh UI/UX and work autonomously. No Issue number was
provided. The existing mixed branch, unrelated files, saved database and media
were preserved. No commit, push, PR submission, merge or deployment was performed.

Discover now offers Bibi menu search against actual catalog records, with local
or provider attribution and explicit no-match/unsupported constraints. Planner
separates saved plans from meals actually eaten, including optional real spending,
unknown nutrition, removal and repeat-day actions. Profile shows server-derived
CP, levels, badges, opt-in campus/faculty ranks and a private canteen/date heatmap.
Table provides a meal-party lobby with creation, capacity-safe membership,
cancellation, self-attendance and canonical private group chat; dating and existing
chats remain reachable. Feed retains questions/polls/audiences and adds a fresh
camera photobooth: preview up to four frames, choose one, explicitly publish.

UI follows white/ink, cobalt and yellow, readable native typography and semantic
icons, consistent labels, wrapping controls and reduced motion. The user-provided
[Anti-AI-UI reference](https://github.com/Vanszs/Anti-AI-UI) informed the removal of
generic visual defaults. It was read as guidance, not installed as a dependency.

## Changed files

This is a task manifest, not the complete diff of the mixed branch.

- Client routes `(tabs)/index.tsx`, `planner.tsx`, `social.tsx`, `together.tsx`,
  `profile.tsx`, tab layout and `login.tsx`: five Club flows and schema0014 health.
- Shared components `tokens.ts`, `ui.tsx`, `BiteTabBar.tsx`, `ClubHero.tsx`,
  `NutritionSummary.tsx`: visual system, accessible tab selection and truthful
  planned nutrition. Existing route names remain compatible.
- New components `BibiSearch.tsx`, `MealJournal.tsx`, `ClubProfile.tsx`,
  `TableLobby.tsx`, `PhotoBooth.tsx`; typed helpers `api/bibi.ts`, `club.ts`,
  `parties.ts` attached through existing `api/client.ts`; `photoBoothPublish.ts`
  preserves the original audience and frame across uncertain publish retries.
- Backend `food/bibi.py`, `club/{models,schemas,service,router}.py`,
  `together/{parties,party_models}.py`, router registration in `main.py` and
  metadata registration in `migrations/env.py`.
- Focused module interfaces: Food supplies immutable meal snapshots; Social
  supplies photo activity timestamps; Together protects party membership/hosts
  during generic group operations and relationship cleanup.
- Forward migrations `v0013_club.py`, `v0014_parties.py`; schema/import/startup
  helpers `migrate_local.py`, `database_check.py`, `create_test_account.py`,
  `run-local.ps1` and existing migration/account tests now agree on0014.
- Backend `test_bibi.py`, `test_club.py`, `test_parties.py`,
  `test_club_integration.py`, `test_club_migration.py`; client Bibi/Club/party/
  photobooth tests and `e2e/club.mjs`.
- `DECISIONS.md`, `DESIGN_SYSTEM.md`, `docs/API.md`, `SCHEMA.md`, `openapi.json`,
  the plan, this handoff and `docs/archive/prs/PR_SHARED_CLUB.md`: current contract and evidence.

## API, schema and security

Additive authenticated routes `/food/bibi`, `/club/*`, `/together/parties*`;
[API](../API.md) and [schema](../SCHEMA.md) document payloads/limits/privacy.
Migrations0013/0014 add logs/preferences/parties/attendance, preserving existing
accounts, consent, chat/history and private media references. Original saved data
was not upgraded. Synthetic tests exercise0012→0014 and0013→0014, including backup
and repeated-upgrade no-op.

The server derives identity, scoring timestamps, capacity and access. Meal retry
keys survive deletion; changed party-create retries return409. Concurrent guest
joins cannot exceed capacity. Generic group invitations cannot bypass the lobby;
automatic host departure through block/restriction cancels the party. Cancelled
party chats retain canonical member access. Attendance is self-confirmed, not GPS
proof, and grants no extra CP. CP is activity:10,000 per logged meal, at most four
per Taiwan-local server day;50,000 per photo-post day. Deletions remove derived
credit. No health score or proof of attendance is claimed.

Leaderboard consent defaults off. Canonical account privacy, approved follows,
blocks and restrictions apply. Journal/heatmap endpoints accept no target user.
Photo publication keeps the first attempted audience/caption/frame on uncertain
network retries; changing consent cannot silently succeed against an older post.

Bibi is local-only by default. Optional server BIBI_ENABLED/BIBI_API_KEY/BIBI_MODEL
configuration was already covered by the prior contract; no real key was read or
provider call/billing incurred here. Input length, output size, timeout, per-user
and provider rate limits apply. Invalid numeric constraints and unsupported
safety requirements fail closed; model output cannot weaken explicit constraints
or invent prices, nutrition or dishes. No new runtime dependency was added.

## Actual tests and results

Supported test runtimes: Python3.13.15 and Node24.20.0. The imported workspace
virtualenv has unusable links on this Linux machine and system Node is22.22.1;
isolated `/tmp/bite-club-resume-py` and `/tmp/node-v24.20.0-linux-x64` were used.
Do not confuse these temporary runtimes with a repaired default launcher setup.

- Full backend: `/tmp/bite-club-resume-py/bin/python -m pytest -q` from backend —
  **284 passed**. One Starlette/AnyIO dependency deprecation warning.
- `/tmp/bite-club-resume-py/bin/python -m ruff check backend` — **passed**.
- Script tests `python -m pytest scripts/test*.py -q` — **28 passed,3 skipped**
  (Windows PowerShell unavailable on Linux).
- Node24 `npm test` — **63 passed**; `npm run typecheck` and `npm run lint` —
  **passed**. This includes uncertain publish/audience regression tests.
- Expo web export with `EXPO_PUBLIC_API_URL=http://127.0.0.1:8765/api/v1` to
  `artifacts/web` — **passed**. Export target is browser QA, not public hosting.
- `python scripts/startup_smoke.py` — **passed**, real loopback HTTP startup,
  auth/provision/reuse/logout, catalog/planner/profile on disposable SQLite.
- `BITE_TEST_PYTHON=/tmp/bite-club-resume-py/bin/python node e2e/club.mjs` —
  **passed**: two UI registrations; Bibi; actual meal/spending/private isolation;
  Profile CP/heatmap/opt-in; party create/join/attendance/chat/cancel/dating;
  fake-camera crop/explicit private publication/CP; all five tabs at320/390/768/1280.
  No uncaught page errors or unexpected failed requests. Cancelled superseded
  reads are reported separately. The stdio bridge exercises actual FastAPI,
  SQLite and rendered Expo, without proving TCP/CORS or physical camera behavior.
- Browser evidence: `.cache/club-implementation/browser/results.json`,
  `browser.log`, responsive PNGs and functional screenshots. Initial failed
  tab aria-selected evidence remains in `failure.txt`; final run passes after
  the explicit web accessibility attribute was added.
- Independent source reviews found Bibi invalid-budget bypass, party host cleanup
  and uncertain photo audience bugs; tests reproduced them and fixes were
  reviewed. Final Club and scoped retry/host reviews report spec/quality PASS.
- Scope checks for food/social/together against origin/main — **failed** on the
  preexisting mixed workspace and this coordinated shared assignment. No changed
  ownership rules, misleading base or approval exemptions were used. Logs in
  `.cache/club-implementation/scope-*.log`. Full branch whitespace check also
  reports preexisting skill/CRLF changes; task-specific UTF-8/newline/trailing-whitespace validation passed for20 task files.
- Maintained OpenAPI equality against `app.openapi()` — **passed**.
- Visual inspection of final desktop Discover, mobile Planner, narrow Profile
  and heatmap screenshots — **passed** for the reviewed frames.

## Incomplete criteria and limits

- Four-frame composite native export is **not implemented**. Photobooth publishes
  one explicitly selected fresh frame. Gallery bypass and Instagram cross-posting
  were not added.
- QR attendance aid is **not implemented**; attendance uses authenticated explicit
  self-confirmation. No real-location/anti-cheat claim.
- Physical iOS/Android, real camera/GPS permissions, native performance, screen
  readers, large native font scales and final human visual acceptance **not run**.
- Real Gemini model/network/billing **not run**. No SSO, push/widget delivery,
  verified faculty identity, real vendor nutrition or fabricated campus menus.
- Repeat next week means copying the selected day to+7, not copying a whole week.
  Existing-plan protection is a client check; concurrent other-device replacement
  remains possible under the existing save-plan API.
- Journal per-date UI shows at most500 logs and labels that cap. Stats derive from
  all own undeleted logs. High-volume scale/anti-cheat are not established.
- OPEN product policies outside Club, including memory edit/delete, were not
  silently settled. TA confirmation of the Python grading metric remains human
  follow-up; no completion percentage or grading compliance is asserted.
- Existing saved database is not migrated; owners must review/backup before any
  real upgrade. No claim is made that this mixed branch is integrated or released.

## Integration and next steps

Review task-specific changes rather than staging the whole mixed branch. Validate
against a human-selected baseline and obtain affected-owner review before merge.
Use docs/RUNNING.md and pinned runtimes to prepare a clean clone. Follow the
existing explicit migration/backup workflow for a selected local database; this
handoff does not authorize overwriting another developer's environment/data.

Source before-images: `.cache/club-implementation/before`, `resume-before`,
`bibi-feed-before` and `.cache/club-journal/before`; logs/review package remain in
`.cache/club-implementation`. Temporary synthetic DB/media from smoke and browser
fixtures are removed by their harness. Prepared PR: [PR_SHARED_CLUB.md](../archive/prs/PR_SHARED_CLUB.md).
