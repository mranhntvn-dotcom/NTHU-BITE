# ACCOUNT-TOGETHER-POLISH handoff

**Owner:** Accounts/Social + Together, coordinated direct leader assignment  
**AI agent:** Codex  
**Branch / Issue:** feature/accounts-together-reform; no Issue supplied  
**Date:** 2026-10-18  
**Status:** Ready for cross-owner review; native/HTTP-browser acceptance remains limited  
**Owner scope / base:** Existing dirty workspace retained; HEAD `46b1f79`  
**Approval:** Direct instruction to prioritize completing existing Account and Together
features; scope/classification recorded in the refinement contract.

## Summary

Complete and verify the existing account/Together refinement: persistent settings,
Food Passport/stories, actual match introduction receipts, Secret Menu, Meal Tickets
and Our Table. Fix validation, prompt lifecycle and client recovery problems found
during verification. Keep canonical relationships, privacy and streak policy.

The running local backend was restarted only after its recorded process was
verified against this clone's exact startup script. Health is ok/0011/test, the
served OpenAPI has all 95 paths and the new catalog-ID bound, and Expo is running.
No saved database migration, reset, account reseed, push or merge occurred.

## Changed files in this follow-up

- `backend/app/modules/auth/customization.py`: strict positive SQLite-safe Passport IDs.
- `backend/app/modules/together/community.py`: cancel every active Bibi prompt;
  generic Play prompts exclude the explicitly selected, dish-required Secret Menu.
- `backend/app/modules/together/experiences.py`: actual-active-match receipt guard;
  decorator lint correction.
- `backend/app/modules/together/meals.py`: validate canteen/shop/dish IDs before SQLite.
- `backend/app/main.py`, `backend/migrations/env.py`: import-order corrections only.
- `backend/tests/test_account_experiences.py`: expanded authorization, expiry,
  rapid-prompt, strict-ID, late-attendee consent/credit and unavailable-favorite tests;
  fixture registration works both standalone and with explicitly selected reform tests.
- `backend/tests/test_media_policy.py`: isolate the 5 MB avatar test's media directory.
- `apps/client/app/chat.tsx`: preserve drafts through transport faults; clear private
  state/dialogs on authorization denial; isolate read-receipt failures; prefer active
  prompts, reset old answers and display correct RSVP/attendance/revision actions.
- `apps/client/app/person.tsx`: scope Passport/ticket state to the viewed person.
- `apps/client/src/components/FoodPassport.tsx`: remove unavailable saved choices.
- `MealPlanner.tsx`, `src/mealTime.ts`, `tests/meal-time.test.mjs`: real Taiwan calendar
  validation, future-time guidance, bounded attendance window and submission feedback.
- `MealTickets.tsx`: refresh sharing state and preserve navigation on an empty older page.
- `MatchMoment.tsx`: show failed acknowledgement inside the introduction sheet.
- `OurTable.tsx`: close editing access when the current role no longer permits it.
- `TogetherHub.tsx`: retain list/queue/invitation data during foreground polling.
- `src/components/ui.tsx`: expose web toggle state for explicitly selectable buttons;
  preserve native state and visual styles. Ordinary action buttons remain ordinary actions.
- `e2e/account-together-polish.mjs`: compiled-UI workflows with three disposable accounts.
- `e2e/in-process-transport.mjs`: deliberate shutdown handles pending polling requests;
  unexpected fixture exits still fail.
- `scripts/web_smoke.py`: optional real-HTTP execution of the new browser suite.
- `docs/API.md`, `docs/SCHEMA.md`, `docs/openapi.json`, refinement contract/checkpoint,
  this handoff and `docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md`: synchronize implementation and evidence.

Client filenames abbreviated above are under `apps/client/src/components/`, `src/`,
`tests/` or `e2e/` as indicated. These are changes to the previously dirty implementation;
the full branch diff also contains earlier tasks and requires coordinated review.

## API / schema impact

No new migration or dependency. Existing 0011 personalization/experience routes
are now documented/exported: 95 paths, including the 12 absent from the prior JSON.
Passport and meal catalog references reject coercion, booleans and values outside
positive signed 64-bit integer range with 422. No actor ID, client credit or
completion timestamp is trusted. No privacy, session or streak/recovery policy changes.

The existing local 0011 database and private media were preserved. Disposable
tests cover forward migration/preservation; this follow-up did not upgrade saved data.

## Actual validation

- Backend full suite: **203 passed**, one upstream Starlette/AnyIO deprecation warning.
  Command: from backend, `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider
  --tb=short --basetemp <unique-root-.local-path>`, `DATABASE_URL=sqlite:///:memory:`.
- Focused experience suite plus explicitly selected reform integration case:
  **21 passed**, same upstream warning. This also verifies fixture selection stability.
- Client `npm.cmd test`: **51 passed**, zero skipped; typecheck and ESLint passed.
- Ruff over `app tests migrations ../scripts/web_smoke.py`: passed.
- `node e2e/export-test.mjs`: final compiled Expo web export passed.
- New browser suite: **8 workflow groups passed, zero uncaught page errors**.
  The compiled UI talks to real FastAPI/SQLite through the existing stdio TestClient
  bridge. No successful API response is mocked. One transport-only abort deliberately
  tests offline draft preservation; a real restriction mutation tests permission loss.
  Profile widths 320/390/1280px have no horizontal page overflow. Settings, Secret Menu,
  Passport/ticket and Our Table screenshots were captured and visually inspected.
- Existing matching/group browser suite: **6 workflow groups passed**, zero page
  errors and clean exit after the shutdown fix. Social/Together V2: **11 checks
  passed**, including simulated camera/GPS, outsider denial, avatar and notifications.
- `scripts/startup_smoke.py`: real TCP startup/auth/account reuse/catalog/planner/
  profile/logout-revocation smoke passed on a disposable database.
- `python -B -m unittest discover -s scripts -p 'test_*.py'`: **30 passed, 1 expected
  skip**. Printed failing-command examples are fixtures asserted by the test suite.
- Live service read-only checks: API ok/0011/test; 95 served OpenAPI paths with new
  catalog-ID bound; Expo `packager-status:running`.
- Final static/document checks passed: TypeScript, ESLint, Ruff, browser-script
  syntax, `git diff --check`, exact stored/current OpenAPI equality, UTF-8/newlines
  in seven affected documents and all 17 relative links. Existing source CRLF
  conversion warnings remain informational.
- Social and Together scope gates against `origin/main` fail on the broad existing
  cross-owner branch/workspace (4075 paths at the recorded pre-handoff check).
  No ownership policy, exemption or misleading base change. Logs are ignored under
  `.cache/account-together-polish-scope-{social,together}.txt`.

Evidence: `.cache/account-together-polish-web/result.json` and screenshots;
matching/group report under `.cache/accounts-together-web/`; V2 evidence under
`.cache/account-together-polish-v2/`. All use synthetic disposable users/data.

## Failed/intermediate checks and resolved causes

- An initial full run had 196 passes and four Windows IPv4 socketpair setup errors;
  the escalated rerun passed all then-current 200 tests. The final expanded suite
  subsequently passed 203. No test was removed or weakened.
- An expanded run exposed generic Play randomly choosing the dish-required Secret
  Menu: 201 passed, one failure. Excluding that explicit template from generic
  selection and adding a deterministic regression resolved it.
- The first new rapid/expiry tests patched shared `time.time`, expiring auth tokens;
  corrected them to replace only the activity module's clock object. One focused
  selection also exposed the old test-module plugin fixture-registration conflict;
  explicit fixture reference fixed it without copying fixture implementation.
- Browser test development corrected an ambiguous signature-dish locator and the
  expected 204 restriction response. Web toggle metadata was genuinely missing and
  is now asserted. An existing browser suite completed every assertion but failed
  during deliberate bridge shutdown with a pending poll; shutdown handling is fixed.
- Real-HTTP browser attempts were blocked by `ERR_NETWORK_ACCESS_DENIED` in the
  sandbox and after escalation. The latter rendered accounts/settings but could not
  reach some API calls. Its diagnostic remains in the ignored `failure.json`.
  This is not a full HTTP/CORS-browser acceptance pass. A direct V2 invocation without
  its required fixture also failed connection setup; rerun uses the documented bridge.

## Remaining acceptance / human follow-up

- Real iOS/Android, camera/gallery permissions, SecureStore restart lifecycle,
  keyboard/safe-area behavior, accessibility hardware and native release builds.
- On-site GPS remains separate from approved dorm test mode and new self-attested
  planned-meal attendance. This task does not claim hardware/location proof.
- Full rendered HTTP/CORS flow on a machine/network that permits browser requests.
- Human cross-owner review and an identified integrated commit; no merge/release
  acceptance is implied by tests. Food catalog/nutrition completion remains a separate
  owner dependency; unavailable catalog choices have explicit handling here.
- Shared memory editing/deletion and other OPEN product policies remain undecided.

## Security and privacy

All writes use authenticated identity and existing current membership/privacy checks.
Partial Secret Menu answers never leave the server before reveal. Tickets need
confirmed attendance and each current confirmed attendee's consent; a late third
attendee suppresses publication until they consent and earns no duplicate group
credit. Current profile privacy/restrictions still govern reads. No credentials,
tokens, real photos, personal identifiers or precise locations were added to Git.

## Prepared PR description

Title: Complete Account and Together refinement and harden its core workflows

Finish the existing settings/Passport/Secret Menu/Tickets/Our Table slice with
strict reference/date validation, correct Bibi lifecycle, resilient chat drafts,
clear attendance/sharing states and permission-aware UI. Synchronize schema-0011
API/schema/OpenAPI documentation. Preserve existing data and all streak/privacy
rules; no new dependency or migration.

Validation: 203 backend and 51 client tests passed; typecheck, lint, Ruff, web export,
8 new rendered workflow groups and real TCP startup smoke passed. Utility suite:
30 passed, one expected skip. Native QA and full rendered HTTP/CORS acceptance
remain unverified; Windows network denials and cross-owner scope divergence are
documented rather than bypassed. Existing regression browser suites: 6 matching/group
workflow groups and 11 Social/Together V2 checks passed with no page errors.
