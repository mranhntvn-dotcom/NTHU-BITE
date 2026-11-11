# SHARED-AVATAR-WARDROBE-V3-STUDIO — small-phone pickers

**Owner:** Shared avatar client / Profile  
**Agent:** Codex  
**Date:** 2026-11-09  
**Branch / Issue:** Existing `feature/accounts-together-reform`; direct leader-approved task, no Issue number  
**Status:** Ready for code review; browser/device visual acceptance pending

**Scope / base:** `46b1f797614ab04d966f4d207de28013ec5ea970`. The workspace was already extensively dirty, including the existing untracked studio. Reviewed this task's edits against `/tmp/avatar-studio-before.tsx`. The direct assignment approves the picker and this report.

## Changes

- `apps/client/src/avatar/AvatarStudio.tsx` — the actual studio location (there is no `src/components/AvatarStudio.tsx`). Hair and eyes use bounded horizontal React Native scroll views instead of wrapping rows. All 16 hair cards remain available without a tall two-column list on small phones. Reuses the existing 92px cards, icons, tokens and spacing; cards stretch to the same height within each row. A short English hint explains sideways scrolling, and scroll indicators retain their default behavior.
- `docs/handoffs/SHARED-AVATAR-WARDROBE-V3-STUDIO.md` — this report and prepared PR description.

The shared `Card` implementation, individual accessibility labels/selected states, handlers, catalog order, colors, tab labels and test IDs are unchanged. No API, database, authentication, dependency, navigation or design-token changes. No new security/privacy implications or external services.

## Actual checks

From `apps/client`:

- `npx tsc --noEmit` — passed, exit 0.
- `npm run lint` — passed, exit 0.
- `node --test --test-isolation=none tests/*.test.mjs` — exit 1: **69 passed, 1 failed, 0 skipped**. `real localhost HTTP round trip sends login JSON and authenticated filters` fails at server startup with `listen EPERM: operation not permitted 127.0.0.1`; the sandbox denies sockets. No tests were altered or skipped.
- Read `e2e/avatar-lobby.mjs`, its in-process transport and disposable Python fixture before attempting `BITE_TEST_PYTHON=/media/karl-kulus/Data/NTHU-BITE/.venv/bin/python BITE_BROWSER_OUTPUT=/tmp/avatar-studio-e2e timeout 60s node e2e/avatar-lobby.mjs` — exit 1 at Chromium launch: `sandbox_host_linux.cc:41`, `shutdown: Operation not permitted`. No app assertions ran. The script uses a disposable backend and exported `artifacts/web`, rather than the live 8081 server; that export is also absent in this checkout.

Other checks:

- `curl -I --max-time 5 http://localhost:8081` — cannot establish reachability: `failed to open socket: Operation not permitted`.
- `python3 scripts/check_scope.py --owner social --base origin/main` — exit 1 across 4,883 changed paths in the existing mixed workspace. Log: `/tmp/avatar-studio-scope.log`. No exemptions or policy changes.
- Task diff review and added-line whitespace check — passed.

## Remaining verification / integration

Not run: rendered UI at 320/375px, native iOS/Android, touch scrolling, screen reader, large text, landscape or backend tests. Rerun the failed checks in an environment that permits sockets and Chromium; prepare a current disposable web export for E2E. On small phones, scroll to the last hair/eye card, select it, verify the selected border/state, then change color and save. Check that vertical sheet scrolling and all existing E2E selectors still work. Human visual acceptance remains pending.

No commit, push, stash, reset, branch switch or file deletion was performed. Existing unrelated work and saved database/media were preserved.

## Prepared PR description

**Title:** Make Avatar Studio hair and eye pickers scroll on small phones

Use horizontal scroll rows with existing fixed-width catalog cards for hair and eyes. Preserve card labels, selection semantics and existing E2E selectors. TypeScript and lint pass; Node tests report 69/70 with a sandbox socket failure. Browser E2E is blocked at Chromium launch; narrow-phone visual acceptance is pending. No API, schema or dependency changes.

## Verification by Claude Code outside the Codex sandbox (2026-11-09)

- `apps/client`:
  - `npx tsc --noEmit`: passed.
  - `npm run lint`: passed.
  - Node tests: **70/70 passed**.
- `e2e/avatar-lobby.mjs` against a fresh `artifacts/web` export, with `BITE_TEST_PYTHON=<repo>/.venv/bin/python`: **all 7 checks pass**. These include:
  - the Studio save and outfit code
  - the 3D lobby
  - "No page errors"
  - the fallback to the 2D avatar when the GLB fails to load
- The script's attachment-point list was stale: the `tail` point added by accessories v2 was missing. The assertion is updated.
- Screenshots: `.cache/avatar-lobby/browser/`. `studio-face.png` shows the shared GLB rendered by three.js in the Studio.
- **Still not done:** the layout on a real 320 px phone. The e2e viewport is 390 px.
