# Actual verification — MVP-COMPLETION resume


## Table/Profile checkpoint — 2026-11-08

Current behavior, exact checks, native limitations, Python measurement and live
preview preservation are recorded in [SHARED-TABLE-PROFILE](handoffs/SHARED-TABLE-PROFILE.md).
The example character is CC0; personal modeling and actual NTHU garment assets
remain deferred. Earlier entries below are historical evidence.

> Historical/checkpoint material below may describe older source or environments.
> Current setup: [RUNNING.md](RUNNING.md). Current implementation and acceptance:
> [documentation map](README.md#current-work-and-acceptance). Do not treat older
> schema versions, test counts or missing-dependency diagnoses as current facts.

## Social/Together V2 — 2026-10-15

153 backend tests passed; Ruff passed;42 Node tests, TypeScript and ESLint passed;
root script tests31 run/one expected skip passed. Clean test/normal web exports,
generated OpenAPI, real HTTP startup smoke and persisted schema0007/integrity/FKs
passed. Three-account Edge V2 rendering passed via **in-process FastAPI transport**,
with synthetic camera and no GPS permission for dorm mode; no page errors.
This is separate from real-browser TCP/CORS and real-device verification.

Saved DB backed up/upgraded, three sourced campus venues configured and local
GPS temporarily disabled by explicit leader instruction. The initial startup
blocker (old backend PID2212) was resolved through a guarded Windows/UAC restart
on2026-10-15. Backend0007 and Expo now run locally; health reports test mode.
Real-HTTP Edge login and the Together dorm banner were verified with no page
errors; evidence `.cache/restart-bite-20261015/live-report.json`.
Fixed the launcher decoding Metro's `/status` byte-array body; the user's exact
startup command now exits0 and reuses the healthy backend and Expo. Launcher
preflight2 passed/one expected skip; no full app-suite rerun for this script-only fix.
Native camera/GPS/device motion remain untested. Required owner scope gates fail on the older origin/main baseline
and approved coordinated changes; no policy bypass. Full commands/evidence and
resolved failures: [current handoff](handoffs/SHARED-SOCIAL-TOGETHER-V2.md).

## Latest FRIENDS-SOCIAL evidence — 2026-10-11

121 Python tests,39 Node tests, Ruff, client types/lint, clean test/normal exports
and E2E syntax passed. Provisioning11 passed; launcher2 passed/1 skipped. New
privacy tests distinguish Follow from Friend and check feeds/direct images,
bidirectional block, participant+current-friend albums and migration backup/rows.

Rendered workflow is UNVERIFIED: localhost JS denied with ERR_NETWORK_ACCESS_DENIED
in normal and escalated runs. Windows also denied stopping the verified old
port8000 backend; saved DB/live process remain0004 while source requires0005.
No physical-device/QR scan or public release verification. Read
[handoff](handoffs/FRIENDS-SOCIAL.md) for commands, prior failed attempts and next steps.

## Earlier UI-INSTAGRAM evidence - 2026-10-11

The no-green/Instagram visual revision passed 37 Node tests, TypeScript, ESLint,
cache-clean test/normal exports, distinct bundle API-URL checks, scoped fixture
Ruff and syntax/whitespace checks. Real Edge single-account review passed at
320/390/1280px, including selected vegan filters, photos/avatar/profile grid,
sidebar sizing and absence of green interface colors. Screenshots were inspected
by the agent; phones and human visual acceptance remain separate.

The first expanded multi-account attempt reached GPS/streak/shared Memories but
hit an obsolete greeting selector; the selector now checks Profile after login.
The later expanded attempt was denied Together requests with
ERR_NETWORK_ACCESS_DENIED, so the full gate remains unverified. Python product
suite and physical devices were not rerun/tested for this client visual change.
See [the current handoff](handoffs/UI-INSTAGRAM.md) for exact failures and limits.
The older result tables below retain their historical scope.

## Later UI-REFRESH evidence — 2026-10-11

Read [UI-REFRESH handoff](handoffs/UI-REFRESH.md) for the latest own-avatar and
white/pastel apple-design delivery. The current API/saved DB is 0004; preserved
historical 0003 evidence below still describes the earlier MVP run.
New single-account web review passed; expanded multi-account browser acceptance,
physical devices and full daily-plan nutrition requirements remain incomplete.

Branch: feature/mvp-completion. Direct user assignment dated 2026-10-10.
Latest authoritative journals: docs/checkpoints/MVP-COMPLETION.json and MVP-WEB.json.
Historical failed attempts remain in journal history; previous missing-package
reports are not the current environment state.

| Boundary | Actual latest result | Limits |
| --- | --- | --- |
| Python unit/API/migration/privacy/concurrency/streak | 107 passed, one Starlette/AnyIO deprecation warning | Disposable SQLite fixtures; not phone UI |
| Developer scripts | 20 passed, 1 skipped | Missing-package preflight skipped because packages are installed |
| Node transport/session/form/media/validation | 34 passed | Injected transport/storage where appropriate |
| Strict TypeScript + ESLint | Passed | Client app/src |
| Scoped Ruff | Passed | Backend app/migrations/tests plus affected developer scripts |
| Normal Expo web export | Passed | Local dist artifact; no publishing |
| Separate browser-test export | Passed | API URL 127.0.0.1:8765; distinct artifacts/web directory |
| Real HTTP FastAPI startup smoke | Passed | Disposable auth/account/catalog/planner/profile/revocation workflows |
| OpenAPI export | Passed | Actual docs/openapi.json from registered routes |
| Saved local DB integrity | Passed | Revision 0003; integrity/foreign keys valid |
| Core rendered Edge workflows | Passed before final refinements | Real disposable API and three synthetic accounts; mock browser GPS |
| Expanded rendered Edge gate | Unverified; failed due sandbox-denied requests | Failed logs retained, no assertion suppressed |
| Physical devices/native GPS/SecureStore/release | Not run | Requires phones, native location adapter and rehearsal |

All eleven MVP-COMPLETION checks passed in its final attempt. MVP-WEB has its own
unverified status and does not invalidate or broaden those automated boundaries.

## What the tests establish

Private posts: create/own list, decoded/re-encoded metadata-free JPEGs, size/type/
request bounds, generated media keys, missing/invalid references, bearer access,
nonowner denial and owner deletion. No publicly served media directory exists.

Together: server identity/time, no self-invite, participant-only data, invitee-only
acceptance, either-party cancellation, one active pair, mutual confirmation,
unchanged completed retries, concurrent invites/confirms credit exactly once.
GPS tests cover bounds/accuracy/freshness/distance and distinct manual fallback.

Memories: completed-session requirement, append-only contributions by either
participant, participant media/list access and nonparticipant denial.

Streak: atomic server credit, >=3h spacing, three/day cap, exact 72/120h boundaries,
successful recovery only, duplicate/non-creditable sessions, Taiwan midnight and
month reset, reset after expiry/exhaustion. Immutable event records audit credit.
Migration tests preserve seeded v1 user/token/catalog/provenance through head.

Client transport tests cover binary media bearer headers, forbidden image paths,
expiry callbacks, coordinate-free manual requests and 204 deletion in addition to
the existing session/cancellation/form/planner-boundary tests.

## Rendered browser evidence and failures

The initial Edge run passed registration, Discover search/filter/reset/empty
states, dish-linked private post upload/display/delete, Planner/no-match,
two-account invite/accept/mutual GPS/streak, shared memories and outsider-empty
views, profile save/logout/login/refresh, and 320/390/1280px layouts.
A compact record is in docs/checkpoints/mvp-web-core.json.

After tab sizing and retry/manual-fallback refinements, a later run completed all
workflow assertions but failed the final uncaught-error assertion. Diagnostic
network events identified denied Ionicons font requests (ERR_NETWORK_ACCESS_DENIED).
Shared BiteIcon now catches a failed font promise and uses simple fallback marks;
labels remain available. The browser suite also deliberately aborts a font fetch
to exercise that degradation when the runtime is available.

The latest expanded attempt loaded the first account successfully and had no
uncaught page errors, then sandbox denied a second account's health and registration
requests. Other attempts denied the JavaScript bundle itself. MVP-WEB remains
unverified; this is not a claim of a successful final rendered gate.
One intermediate diagnostic edit incorrectly decoded UTF-8 selector text; it was
corrected before final verification. No security settings or ports were changed
to bypass restrictions.

Windows asyncio socket-pair creation also failed intermittently (WinError 10013)
during a test attempt: 72 passed, 32 setup errors, 1 failed. Subsequent full runs
passed, including the final 107-test gate. Ruff failures were fixed and rerun;
checkpoint history keeps the original failures. Script failure fixtures deliberately
print failure messages while asserting that the checkpoint runner records them
correctly; the enclosing 20 tests passed.

## Persistent local state

Before upgrade, a SQLite backup was written under ignored .local/backups.
All original users (3), sessions (4) and catalog rows were preserved, then the
approved explicit demo import added two [DEMO] venues and eight [DEMO] dishes.
Schema is now 0003. Provenance labels invented data; no campus/nutrition facts.
See docs/checkpoints/mvp-local-database.json.

The exposed HEAD demo password was verified already invalid, so current local
credentials were preserved. No real password/token/GPS value was printed.
Failed browser diagnostic logs redact disposable password fields.

## Checks not performed and remaining work

No human browser acceptance session or physical phone test was run. Native GPS
adapter is not installed/cached; native/denied/unavailable GPS uses a labeled
manual fallback. SecureStore, hardware keyboard/safe areas, screen readers, 200%
native font scaling, two-phone real GPS and release performance remain unverified.
No native iOS/Android build, device demo, Expo dependency compatibility audit,
TA Python grading verification, push, merge or deployment was performed.

Working-tree git diff --check passed. Cached diff check reports existing staged
whitespace in the write-swift skill and AUDIT handoff; that user work was preserved.
Broad Social sharing/moderation and memory editing/deletion remain OPEN.
