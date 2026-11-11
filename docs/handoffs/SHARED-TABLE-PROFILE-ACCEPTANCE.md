# SHARED-TABLE-PROFILE-ACCEPTANCE — automated checks and device handoff

**Owner:** Coordinated Together / Social / shared QA

**Agent:** Codex; inline execution, no delegated agents

**Branch:** Existing `feature/accounts-together-reform`; no Issue supplied

**Date:** 2026-11-08

**Status:** Automated verification passed; human/device/integration acceptance pending

**Base:** `46b1f797614ab04d966f4d207de28013ec5ea970`, with pre-existing mixed changes.
Direct assignment: execute the Table/Profile follow-up task list. Preserve saved
data and previous work. No commit, push, PR submission, merge or deployment.

## Result

A valid Table filter, `date=9999-12-31`, previously raised `OverflowError` while
constructing the following midnight. The upper-bound calculation now handles the
maximum date without constructing year 10000. Ordinary Taiwan-local day boundaries
retain their existing calculation. Both extreme valid dates return an empty page.
No route, schema, permission, dependency or product policy changed.

Sixteen new Python acceptance cases cover simultaneous last-seat requests,
simultaneous idempotent creation, conflicting retry content, simultaneous outfit
saves, exact attendance boundaries, duplicate attendance, cancellation/history,
member-chat revocation, pending/approved/removed follows and both directions of
block/restriction. They also verify that adding another user's ID to journal or
Activity requests cannot expose their meals, spending or heatmap.

A new three-account browser check covers a lost create response **after the real
server has committed**, recovery with the identical draft/key and no duplicate,
keyboard join, full-table rejection, outsider chat denial, leave revocation,
cancelled history, maximum-length identity/bio/title at 320px, and refreshing an
already-open Profile after its owner makes it private. No success API is mocked.

The banner browser check now generates its own tiny synthetic PNG/GIF/MP4 inputs.
It no longer depends on ignored fixtures left by an earlier session. The Python
generator refuses nonempty output and FFmpeg refuses file overwrite. Its output
is disposable and removed by the browser check.

## Task-specific files

- `backend/app/modules/together/parties.py`: maximum-date fix and existing lint.
- `backend/tests/test_table_profile_acceptance.py`: 16 new API acceptance cases.
- `apps/client/e2e/table-profile-acceptance.mjs`: three new rendered acceptance gates.
- `apps/client/e2e/profile-banner.mjs`: self-contained synthetic fixture setup.
- `scripts/generate_banner_fixtures.py`: bounded local QA asset generation.
- `backend/app/modules/club/wardrobe.py`, `backend/tests/test_table_profile.py`:
  fix existing Table/Profile lint without changing behavior.
- `backend/app/main.py`, `backend/migrations/env.py`: import ordering/grouping only;
  imported names and non-import statements were compared with the before-state.
- Task plan, this handoff and `docs/archive/prs/PR_TABLE_PROFILE_ACCEPTANCE.md`.

## Actual verification

Evidence: ignored `.cache/table-profile-acceptance/`.

| Check | Actual result |
| --- | --- |
| `BITE_PYTHON=... bash scripts/test.sh` | 308 backend tests; 34 script tests, 3 Windows-only skips; 63 client tests; Ruff, TypeScript and ESLint pass |
| New Python acceptance cases | 16 pass; the maximum-date case failed with `OverflowError` before the fix |
| `node e2e/export-test.mjs` | Web export passes |
| `npx expo export --platform android --output-dir artifacts/table-profile-acceptance-android` | Android bundle export passes; no device installation |
| `node e2e/table-profile.mjs` | 8 gates pass with reduced motion and 8 with full motion |
| `node e2e/profile-banner.mjs` | 6 gates pass with newly generated inputs, including actual picker and muted playback |
| `node e2e/club.mjs` | 8 gates pass, including all five tabs at 320/390/768/1280/1440px |
| `node e2e/table-profile-acceptance.mjs` | 3 new gates pass; zero page errors |
| `python scripts/startup_smoke.py` | Real TCP startup/auth/catalog/planner/Profile/session-revocation smoke passes |
| `python scripts/check_character_asset.py` | Local CC0 GLB validates, including zero external URIs |
| Fixture safety check | PNG/GIF/MP4 generation passes; rerun against nonempty output exits 2 without changing file hashes |
| Original saved database | Before/after SHA256 matches; no migration or reset of saved data |
| Social and Together scope checks against `origin/main` | Nonzero on the pre-existing mixed/shared branch; no exemption or alternative base |

Browser suites use exported Expo with real disposable FastAPI/SQLite over stdio;
they do not prove browser TCP/CORS, phone LAN connectivity or native rendering.
The separate TCP smoke proves only its listed HTTP paths. Screenshots of long
Table details/history, compact Profile with loaded 3D and private Person shells
were inspected. No overflow was found at the exercised sizes.

Initial runs are retained: the old backend had 292 passing tests; new maximum-date
coverage failed before correction. Two QA fixture assumptions were corrected
(avatar input uses `image_base64`; the note must fit its 240-character limit).
The long-identity setup now uses the actual editor so session state updates.
The initial full Ruff run reported 26 existing Table/Profile/import errors;
targeted formatting/import changes resolved all 26. Final integrated output is
`integration-final.log`; it passes with one upstream Starlette/AnyIO warning.

## Reproduce without personal data

Install the pinned Python/Node runtimes and manifests from `docs/RUNNING.md`.
Use an absolute path to a working Python environment:

```bash
export BITE_PYTHON=/absolute/path/to/venv/bin/python
export BITE_TEST_PYTHON="$BITE_PYTHON"
bash scripts/test.sh
cd apps/client
node e2e/export-test.mjs
node e2e/table-profile-acceptance.mjs
node e2e/table-profile.mjs
BITE_BROWSER_MOTION=full node e2e/table-profile.mjs
node e2e/profile-banner.mjs
node e2e/club.mjs
```

Playwright's matching Chromium must be installed. No saved DB, `.env`, credentials,
private media or earlier `.cache/profile-banner/fixtures` directory is required.
Browser output is local under ignored `.cache`; fixtures create disposable schema
0016 databases. This session used Python 3.13.15 and Node 24.20.0 in separate `/tmp`
environments because older recorded environments were absent or not runnable.

## Device and human acceptance still required

Record tester, device, OS/build, tested commit and result for each row. **Every row
below is pending on both physical Android and physical iOS.** Use synthetic
accounts and a separately selected demo DB; never migrate the original by default.

| Owner | Acceptance procedure |
| --- | --- |
| C / Table | Host creates a two-seat table; guest joins and exchanges messages; a third account is rejected. Guest leaves and loses chat access; host cancels; history remains visible. |
| C / Table | Exercise a failed create response and retry; confirm one table and a retained draft. Check keyboard, scroll, filters, Inbox and accessibility on the phone. |
| B / Profile | Edit name/bio/avatar; pick and save image/GIF/video banners; cancel/remove/re-login. Confirm muted playback, pause on background and reduced-motion poster. |
| B / Profile | Rotate 3D, save/cancel Wardrobe, reopen after login and test static fallback/performance on the actual GPU. |
| B + C | Pending follow cannot read private assets; approval grants access; removal, restriction and block revoke it. Test with a third account and previously known media URLs. Journal/Activity remain owner-only. |
| B + C / shared | Test backend LAN address, CORS, native permission denial/retry and relevant camera/GPS/matching flows; party attendance remains self-declared. |
| Leader + affected owners | Accept visuals and split/review the mixed branch into scoped PRs; rerun the required checks on the selected integrated commit before the 24 November pitch. |
| Leader / TA | Confirm the actual project-wide Python grading metric before claiming compliance. |

No device, LAN-phone, GPS, native video/rendering, screen-reader, release-install
or human visual acceptance was performed. Android export is not native acceptance.
The source is not a committed/reviewed release candidate yet. Real NTHU garments,
personal modeling and a Roblox-style wardrobe remain future assignments; shared
memory edit/delete policy remains OPEN.

## Python and preservation

The declared whole-project inventory reports **60.63% Python by nonblank lines**
and **38.99% by source bytes** at this task checkpoint; exact paths/counts are in
`source-metrics.json`. This is source composition, not MVP completion or proof of
TA compliance. No padding, dependency/generated-code counting or authored-source
deletion was used.

Only synthetic accounts and disposable DB/media were used for writes. Original
saved DB and earlier preview directories are retained. The task-specific patch
and before/after file manifest are under the evidence directory so reviewers can
separate this work from the existing mixed branch. No ownership policy or scope
base was changed. PR draft: `docs/archive/prs/PR_TABLE_PROFILE_ACCEPTANCE.md`.
