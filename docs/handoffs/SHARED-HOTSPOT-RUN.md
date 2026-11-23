# SHARED-HOTSPOT-RUN Handoff — local phone hotspot

**Owner:** Direct shared runtime assignment from project leader\
**AI agent:** Codex\
**Branch / Issue:** team/development-baseline; direct assignment, no Issue supplied\
**Date:** 2026-10-15\
**Status:** Running again at user request; current Wi-Fi192.168.103.40\
**Base:** a700d9e; existing mixed-task changes preserved\
**Authorization:** User requested starting the app on the phone's shared network
for computer and phone testing. Runtime-only LAN overrides; no committed shared
configuration or feature changes.

## Summary

### 2026-11-23 hotspot launch

Started the configured local FastAPI database and Expo Go on the Wi-Fi network
`iPhone 18 Pro Max`. FastAPI listens at `http://10.96.82.39:8000/api/v1`. The
Expo Go URL is `exp://10.96.82.39:8081` and the browser URL is
`http://10.96.82.39:8081`. The QR is in
`.cache/run/hotspot-20261123/expo-go.png`.

Metro failed in the original checkout with an unreadable dependency. Windows
reported that D: needed a full repair. Expo uses a temporary copy of the current
tracked client files under `%LOCALAPPDATA%/NTHU-BITE/hotspot-20261123`, with
dependencies installed from the lockfile and LAN settings in a local env file.
Edits in the original client are not reflected in this copy. Only this handoff
and local runtime files were changed. No API, schema, or firewall changes.

Read-only SQLite integrity and foreign-key checks passed. FastAPI returned HTTP
200 with schema 0019. Metro returned the SDK 58 iOS manifest and bundle, which
contained the hotspot API URL. The LAN web page and web bundle returned HTTP
200, and the web bundle also contained the hotspot API URL. Physical iOS
launch, authenticated UI flows, camera capture, and full regression tests
were not run.
The repo-wide diff check could not read an existing Git object on D:.

Bibi and BITE Vision Receipt were enabled for the backend process. Antigravity
initially returned HTTP 401. Opened the interactive Google sign-in in Windows
and verified that AGY was available again. Both live API routes returned HTTP
200 with provider `agy` using a demo account. Bibi returned five dishes for a
synthetic prompt, and Receipt read one item and NT$100 from a synthetic image.
The demo session was logged out. A physical iPhone needs a compatible SDK 58
Expo Go build.

Prepared PR description: document the hotspot startup and verification of
Bibi and BITE Vision Receipt through AGY. No PR opened.

Publication/cleanup follow-up, 2026-10-15: the user requested clearing test data
and pushing the source snapshot. Stopped the verified prior app processes,
privately backed up and cleared local test data/cache, then restarted on the same
Wi-Fi IP. Current logs are `.cache/run/hotspot-20261015-161115/`; launcher PID14400,
actual API PID7476, Expo PID16328 are observations, not blind shutdown targets.
The app now has zero accounts and requires fresh registration. Existing three
real venues/two shops remain; DEMO dishes were removed. See
[TEAM-PUBLISH-002](TEAM-PUBLISH-002.md) for the exact cleanup and verification.
The startup records below refer to previous processes/logs removed during cleanup.

Latest restart, 2026-10-15: direct user request (English translation) “run the app”. Started the
existing FastAPI/Expo application outside the sandbox on the current Wi-Fi IP
`192.168.103.40`, using process-only API/CORS/packager overrides. Computer web:
http://localhost:8081; LAN web: http://192.168.103.40:8081; Expo Go:
`exp://192.168.103.40:8081`. Existing dorm test mode remains active.

Current logs: `.cache/run/hotspot-20261015-153529/`; runtime metadata:
`.cache/run/hotspot-runtime.json`; QR: `.cache/run/hotspot-expo-go.png`.
Launcher PID14300, actual API PID22372, Expo PID3708 were observed at startup;
revalidate process identities before any later shutdown.

Actual restart checks: dependency preflight passed; read-only saved SQLite0007
integrity/foreign keys passed; API health HTTP200; rendered Edge login HTTP200,
browser-to-API fetch HTTP200, zero page errors. Both iOS/Android SDK55 manifests
and native bundles returned HTTP200 and contained the current LAN API URL.
Full Python/client tests, typecheck/lint, feature scope gate and physical-device
camera/authentication checks were not run for this runtime-only restart.
No source/API/schema/env/data changes, migration, account provisioning, firewall
change, Git operation or public deployment. Only this handoff and ignored runtime
artifacts changed. Phone connectivity still needs confirmation on this network.

PR description for restart: Record the requested local app restart on the current
Wi-Fi address with process-only overrides and passing browser/API/native bundle
smoke checks. Documentation only; no PR opened, push or merge.

The remaining sections describe the earlier network session and shutdown.

Shutdown follow-up, 2026-10-15: user explicitly requested turning off app hosting.
Revalidated command lines against this session before stopping Expo PID13784 and
FastAPI PID19228 with approved execution outside the sandbox. Python launcher
PID16712 exited with its child. Verified no TCP listeners remain on ports8000 or
8081 and no Python/Node/tunnel processes remain in the inspected process list.
Only this handoff changed; no app configuration, database or media changes.
Python/client tests, lint/typecheck, UI and feature-owner scope checks were not
run for this runtime shutdown. The startup and connectivity results below are
historical; the app is currently offline. No PR, push or merge was performed.

Started FastAPI and Expo on the current Wi-Fi network, named
`iPhone 18 Pro Max 8` (Windows network name; actual WLAN SSID is
`iPhone 18 Pro Max`). User confirmed Xiaomi17 is the hotspot host.
Computer Wi-Fi address: `10.205.26.39`.

- Computer web: http://localhost:8081
- LAN web: http://10.205.26.39:8081
- Expo Go: `exp://10.205.26.39:8081` (SDK55)
- API: http://10.205.26.39:8000/api/v1
- QR: ignored `.cache/run/hotspot-expo-go.png`

API binds specifically to the Wi-Fi IPv4 address. Expo uses LAN mode with an
explicit packager hostname. Both platform bundles contain the LAN API URL.
Existing dorm-test configuration remains active; no location requirement was
enabled or disabled by this task.

## Changed files and runtime

Only this handoff is added to reviewable source. Ignored `.cache/run/` holds
the startup script, process metadata, logs, QR, screenshots and smoke scripts.
Client/backend `.env` files, source, database schema and user data were unchanged.
`CORS_ORIGINS`, `EXPO_PUBLIC_API_URL` and the packager hostname are process-only
overrides. CORS permits the two existing loopback origins and the exact LAN web
origin. No firewall rules were changed; existing Python/Node inbound Allow rules
cover both Public and Private profiles. Current Wi-Fi profile is Public.

Use `.cache/run/hotspot-runtime.json` for log locations and launch PIDs. Current
venv launcher PID is16712; actual API listener observed was19228, Expo13784.
These are observations, not safe future stop targets: verify current listener
ownership and command lines before stopping. Only the two servers created by
this task were stopped/replaced after verifying their identities.

## Actual checks

- `python -B scripts/database_check.py`: PASS; saved SQLite0007, integrity and
  foreign keys. Read-only check; no migration/import/account provisioning.
- LAN API health: HTTP200, status=ok, schema0007, confirmation mode=test.
- LAN login CORS preflight: HTTP200, exact LAN Access-Control-Allow-Origin.
- Expo status: packager running; LAN web and localhost web both HTTP200.
- `node .cache/run/check-hotspot.mjs`: PASS; installed Edge rendered the real
  login screen over LAN HTTP, browser fetch reached the API, zero page errors.
  Desktop/mobile-width screenshots and JSON report are in `.cache/run/`.
- `node .cache/run/check-hotspot-native.mjs`: PASS; iOS/Android manifests and
  native launch bundles HTTP200, SDK55, LAN packager and API addresses verified.
- Windows network/listener/firewall checks: PASS after read-only escalation;
  sandbox CIM access had been denied.
- `git diff --check`: PASS; existing LF/CRLF notices only.
- Initial Expo invocation combined mutually exclusive `--lan`/`--offline` and
  failed; corrected to `--offline`, which the installed CLI resolves to LAN.
  Initial browser check used an absent placeholder; corrected to the existing
  accessible Username label and reran successfully.
- Full Python/client regression, typecheck/lint and feature-owner scope checks:
  NOT RUN for this runtime-only direct assignment; no feature owner is assigned
  and the existing mixed-task worktree was not claimed as this task's changes.
- Physical iPhone/Android runtime, camera, authenticated flows and phone-to-host
  connectivity: user attempted Xiaomi Chrome/API and Expo Go against the first
  sandbox-launched servers; both failed to load. After the approved restart outside
  the sandbox, user confirmed both Chrome and Expo Go successfully connect.
  Camera/authenticated feature acceptance remains untested in this task.

## Limits and follow-up

Follow-up: user confirmed both Chrome/API and Expo Go failed on Xiaomi17, which
hosts the hotspot. IP and local services remained correct. A deeper read-only
Firewall inspection found an enabled inbound Block rule named
`codex_sandbox_offline_block_inbound`, despite the existing executable Allow rules.
The initial servers had been launched inside the sandbox. Restarting outside it
resolved the user's reported remote ingress failure.

Restarted the two verified task-owned listeners through approved
`require_escalated` execution, outside the sandbox. Did not disable, remove or
modify any Firewall/security rule. PowerShell Stop-Process failed, and sandbox
taskkill was denied; approved taskkill stopped Expo gracefully and required /F
for the identified idle Python API. No unknown process was terminated.

Post-restart health/Metro HTTP200; read-only saved-DB integrity/FKs and original
row counts preserved. Reran native bundle and rendered-browser checks. Never
start LAN demo services from the offline sandbox; use normal user PowerShell or
approved execution outside it. Current logs are in
`.cache/run/hotspot-20261015-143815/`. User then explicitly confirmed:
English translation: "Both Chrome and Expo Go can connect". Physical-phone connectivity is user-confirmed;
camera, authentication and other feature workflows were not newly tested here.

Use Expo Go for phone camera testing. Plain HTTP LAN web does not provide the
secure browser context required by the camera flow. The native bundles being
served does not establish successful installation/execution on a real phone.
Metro printed a React Native DevTools download/cache-permission warning and used
its fallback; web rendering and both native bundle checks passed afterward.
Metro runs in CI mode with automatic reload disabled; this session is for tests.

Keep the computer on the current hotspot. If its DHCP address changes, recreate
the runtime URL overrides and QR. Ignored `.cache/run/start-hotspot.ps1` can start
another session at the recorded address only after its ports are free; it refuses
occupied ports. No public tunnel, cloud deployment, Git operation, database reset,
credential exposure or authentication-policy change occurred.

## Prepared PR description

Shutdown follow-up: document the user's requested stop of the local Expo and
FastAPI servers. Verified process identities before termination and confirmed
ports8000/8081 have no listeners. Documentation only; no API/schema/config changes.

Record a local hotspot testing session for the direct SHARED-HOTSPOT-RUN task.
The application runs through the computer's Wi-Fi IP with process-only API/CORS
overrides, leaving existing implementation and local data intact. Verified real
LAN browser rendering/API access plus iOS/Android bundle delivery. Resolved remote
ingress by restarting task-owned servers outside the offline sandbox; the user
confirmed Chrome/Expo Go connectivity on Xiaomi17. Permissions/camera acceptance
remain for the user. Documentation
only; no PR was opened and no push or merge was requested.
