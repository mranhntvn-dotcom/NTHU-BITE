# SHARED-CLUB-REFINEMENT — original Club fidelity and coherent workflows

- Direct assignment: restore the previously selected Club design with stronger colors,
  add GSAP, refine feature details and audit/clean the repository and documentation.
- Date:2026-11-08. Branch:`feature/accounts-together-reform`, existing mixed work preserved.
- User steering: reduce costly skill usage. Two bounded workers finished their assigned
  slices; no further agents or repeated multi-stage review workflow was used afterward.
- Status: implemented local slice, ready for human review; native acceptance remains open.

## What changed

The production layout now follows the original Club prototype rather than a generic
recolored sidebar: forest/amber/terracotta, warm paper, local licensed Bricolage/DM Sans,
horizontal pill navigation on wide web, mobile bottom tabs, large hero with Bibi,
arched illustrative food photo and a catalog/live-table split. Typography, controls,
status labels and privacy explanations are consistent across the five stable routes.
The illustration is not claimed as a photo of a catalog dish.

Production web uses scoped GSAP timelines for hero choreography, section/card reveals,
mouse-only card feedback and dialog header entry. Navigation/interruption/unmount and
reduced-motion cleanup are explicit. Native uses a separate Reanimated module without
GSAP/DOM imports. No perpetual background loop, scroll hijacking or remote font service.

Specific connected behaviors:

- Discover: hero action focuses Bibi, compact catalog filters, real open-table preview
  and own passport/activity context. Dish details show known nutrients/source and
  route a validated selection to explicit planning or logging.
- Planner/journal: a selected dish can be added without replacing existing meals;
  navigation itself never records intake. Pending writes protect day changes and
  repeated taps; stale reads are cancelled. Unknown/partial nutrition stays explicit.
- Feed: wider bulletin composition, purpose-specific post hierarchy, clear audiences,
  consistent Taiwan timestamps, larger reaction controls and preserved photo consent.
- Table: structured venue/time/capacity, page-scoped All/Upcoming/My filters, explicit
  join confirmation explaining the member chat, and attendance windows refreshed every
  15seconds/focus. The server remains the authority for availability/capacity/time.
- Profile: identity, all-time activity versus period totals, next-level progress,
  coverage-aware spending/nutrition, labeled private heatmap, opt-in ranks, passport,
  tickets and actionable own-post tiles. No fabricated engagement or health scoring.

## Files and contracts

Shared client: `tokens.ts`, `ui.tsx`, `BiteTabBar.tsx`, `ClubHero.tsx`, root/tab layouts,
platform-specific `src/motion/MotionView*`, local font/photo assets and their licenses.
Feature files: five tab routes, `DishCard`, `DiscoverTables`, `BibiSearch`, `MealJournal`,
`TableLobby`, `ClubProfile`, `PostCard`, `PhotoBooth`, `FoodPassport`, `MealTickets`.
Focused startup/test fixes: `scripts/dev.sh`, `test.sh`, `database_check.py`, `Makefile`.
The launcher honors BITE_PYTHON/selected DB, checks supported Node, preserves occupied
processes and does not report frontend readiness after backend failure. `make test`
uses disposable data and now includes Node tests/Ruff/script checks.

Added only explicitly requested GSAP/react integration and a direct Expo-compatible
font dependency; lockfile updated. Existing APIs/schema/auth/data/privacy and route
identifiers remain compatible. No migration or new provider call was performed.
Original DB/private media and the active preview were preserved. No commit/push/merge,
PR submission, public deployment, ownership-policy change or credentials disclosure.

## Repository and documentation cleanup

Initial audit:209 documentation files, no byte-identical duplicates,42 broken local
Markdown file references. Repaired those and55 additional references after archiving
old run/product narratives. File-link audit reports zero unresolved local targets;
external URLs and anchor fragments are not claimed verified. These are automated
content/link/classification checks, not a claim of line-by-line human review of all
binary course documents.

Removed538.27MiB across26 proven disposable pytest-fixture/cache trees. Exact paths,
byte counts and reasons: [cleanup manifest](../maintenance/2026-11-08-cleanup-manifest.json).
Preserved original/private/active DB/media, backups/worktrees, environments, dependencies,
skills, migrations, locks and authored proposal/media deliverables. Large artifacts
containing custom scripts or final deliverables were retained rather than guessed
unnecessary. Installed skills alone do not establish token use; costly invocations
were stopped instead of deleting the team's skill files.

Canonical setup is [RUNNING](../RUNNING.md), indexed by [docs/README](../README.md).
Root WORKFLOW is a concise pointer to TEAM_WORKFLOW. APP_DESCRIPTION is a current
journey map; old detailed descriptions/run observations are in dated archives.
Checkpoint/progress/dependency/verification records carry historical banners.
Historical evidence was not rewritten into invented current success claims.
See [audit](../maintenance/2026-11-08-docs-audit.json) and
[cleanup explanation](../REPOSITORY_CLEANUP.md).

## Actual verification

- Python3.13.15 full backend suite: **284 passed**, one existing Starlette/AnyIO
  deprecation warning. Backend behavior was not changed in this slice.
- Script suite: **28 passed,3 skipped** (Windows PowerShell unavailable).
- Ruff backend plus modified database check: **passed**.
- Node24.20 client: **63 passed**; TypeScript, ESLint and Expo web export: **passed**.
- Earlier reduced-motion Club browser run: seven gates passed after the deliberate
  join confirmation assertion was updated. Extended ordinary-motion run: **eight
  gates passed**, including new dish→plan/log consent, real saved plan, hero focus,
  horizontal desktop navigation and25 screenshots at320/390/768/1280/1440.
- Extended reduced-motion run: **eight gates passed**, separately recorded in
  `.cache/club-refinement/browser-reduced/`. Together the final runs cover50
  responsive tab screenshots. Both final journals report zero page errors or
  unexpected failed requests.
- Browser tests run real disposable FastAPI/SQLite through stdio and fake camera,
  not mocked API responses. Both actor privacy and explicit publishing remain tested.
- Live backend health0014/test mode, read-only preview integrity/FKs and occupied-port
  launcher safety passed. The saved original remains0012. Shell syntax passed. Live localhost8081 rendering/font/API checks passed after
  restarting the verified Expo process with source watching enabled.
- All three owner scope checks against origin/main fail on the preexisting mixed
  branch and coordinated shared work. No policy/base/exemptions changed to conceal
  this. Keep task source before-images in `.cache/club-refinement/before` for review.
- Visual inspection: desktop original-Club composition, mobile layout, Table and
  Profile screenshots reviewed. The small hero/photo label adjustments were checked
  by the final export/reduced-motion browser run.

Evidence/logs: `.cache/club-refinement/` (backend/client/script/types/lint/Ruff/export,
normal/reduced browser results and screenshots, cleanup inventory, scope logs).
The initial browser failure from a test-only guessed URL was corrected to the
existing query endpoint; the application contract was unchanged.

## Limits and follow-up

Physical iOS/Android, screen readers, large font scaling, native FPS/camera/GPS,
real Gemini network/billing and broad release readiness are not verified. No live
provider key was needed. Four-frame composite export and QR attendance aid remain
undelivered. Table filters describe the current paginated page, not an invented
all-campus aggregate. Table previews link to the lobby. Repeat-plan occupancy is
still an existing GET→PUT check, so cross-device concurrent replacement requires
an approved server contract to make it atomic. Food provenance remains whatever
is actually available in the current catalog, never claimed measured nutrition.

Additional diagrams/features, SSO/push/health policies and memory edit/delete were
not silently invented. Human review and selection of an integrated baseline remain
necessary before merge. The root/source cleanup does not rewrite Git history.

## Prepared PR description

Restore original Club composition and add bounded web GSAP/native motion, connected
meal planning/logging, clear Table/chat consent and coherent activity presentation.
Consolidate current guides, repair97 file references and remove538.27MiB of generated
fixtures/cache with an exact manifest. Preserve all saved data and existing privacy.

Validation:284 backend,63 client,28 script tests/3 skips; Ruff/types/lint/export and
ordinary/reduced browser workflows, shell/preview/port-safety checks. Native/provider
acceptance and mixed-workspace scope failure are explicit above. No PR submitted.
