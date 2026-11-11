# SHARED-AVATAR-STUDIO-UX Handoff — Avatar Studio interaction redesign

**Owner:** Shared avatar customization UI / Profile  
**AI agent:** Codex  
**Branch / PR / Issue:** Existing workspace; direct task assignment, no Issue number  
**Date:** 2026-11-10  
**Status:** Implementation ready for review; browser/native acceptance blocked or pending

**Owner scope / base commit:** Only the paths allowed by `docs/agent-prompts/CODEX-AVATAR-STUDIO-UX.md`; HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`. Existing Studio preserved for task diff review at `/tmp/avatar-studio-ux/AvatarStudio.before.tsx`. Many unrelated changes already exist.
**Shared changes and approval:** Leader-approved High-impact avatar refresh, recorded in the assigned prompt. No shared contract changes authorized or planned.

## Implementation plan

The assigned prompt is the approved design. A Studio-local modal is necessary because the shared `BiteSheet` always scrolls all children. Reuse shared controls/tokens, keep preview/tabs/footer fixed, scroll only options, use catalog-derived slot tabs and responsive grids. No new animation is needed.

1. Add behavioral regression tests in `apps/client/tests/avatar-studio*.test.mjs` for synchronous save/outfit exclusion, revision synchronization/retry, retained drafts, undo, discard and empty catalogs. Run them before implementation.
2. Implement the per-opening draft session and catalog helpers under `apps/client/src/avatar/studio/`. Ignore subsequent parent appearance renders while open; preserve server revision semantics and owner-only height.
3. Update `AvatarStudio.tsx`, with local modal/grid helpers under `studio/`: bounded scrolling, fixed status/actions, discard confirmation, preview pose chips, safe catalog selection and consistent optional-item toggles. Keep all existing APIs and rendering contracts.
4. Run requested typecheck, lint and Node suite, attempt the existing e2e script if prerequisites allow, inspect the task diff and scope gate, then record exact results and a prepared PR description here.

## Security/privacy and dependencies

Uses the existing authenticated client, `useWardrobeCatalog`, `CharacterStage`, shared controls and local icons. Python remains authoritative for item validation, limits and revisions. No API/schema/auth/navigation/config/dependency/media changes; no private data copied into source or external service.

## Summary

The preview, horizontal category tabs and Save/Cancel/Undo bar are fixed siblings. Only the option region scrolls vertically. The preview adapts to available height and measured action-bar height, with floating Random look and pose chips on the preview. All item choices use catalog-derived labels, identifiers and ordering; clothing tabs use catalog slots. Phone grids use three or four columns, expanding on wide layouts. Selected cards have a checkmark/text as well as a border, and swatches sit immediately after each grid in the same option scroller. Empty categories render an explicit empty state.

Save stays in the Studio, displays busy/success/error status in the fixed footer, updates the baseline on success and disables itself when clean. Close, Cancel and system back/Escape share the discard guard. Keep editing preserves the active category, option scroll position, form fields and mounted preview. The confirmation moves focus to its heading; modal dismissal returns to the calling control through the platform Modal behavior. New controls are at least 48px. No new animation is introduced; shared buttons and CharacterStage retain their reduced-motion support, and the preview stops animating during discard confirmation.

## Changed files

- `apps/client/src/avatar/AvatarStudio.tsx` — fixed composition, catalog-driven panels, preview controls, shared operation state, opaque outfit-code entry, per-opening lifecycle.
- `apps/client/src/avatar/studio/StudioSheet.tsx` — bounded safe-area/keyboard-aware modal and discard confirmation; reuses shared buttons/icons.
- `apps/client/src/avatar/studio/StudioOptions.tsx` — measured responsive grids, equal-height cards, selection/focus affordances, 48px swatches.
- `apps/client/src/avatar/studio/session.ts` — testable draft/baseline state, write exclusion, revision synchronization, undo and discard guard.
- `apps/client/src/avatar/studio/catalog.ts` — catalog-derived categories, safe layering/accessory selection and partial-catalog randomization.
- `apps/client/tests/avatar-studio-session.test.mjs` — 11 behavioral regressions for session/save/outfit ordering and state preservation.
- `apps/client/tests/avatar-studio-catalog.test.mjs` — five regressions for catalog-derived tabs, empty/partial categories, layering and accessory capacity.
- `docs/handoffs/SHARED-AVATAR-STUDIO-UX.md` — plan, results and prepared PR description.

The existing `apps/client/e2e/avatars.mjs` was read and attempted unchanged. It checks avatar-photo readers, not Avatar Studio; it has no layout selector requiring an update.

## Reliability fixes

1. **Draft reset during editing:** removed the effect depending on `[visible, value]`. Each opening creates its own cloned baseline/draft; parent appearance refreshes do not replace an active draft. Closing unmounts that session; reopening uses the latest parent snapshot.
2. **Double Save and interleaved writes:** the session acquires its lock synchronously before awaiting network work. Avatar saves, outfit writes and code decoding share it. Regular item edits, Undo and dismissal are rejected while busy, even before React updates disabled controls. Late regular outfit selections cannot alter a saving snapshot.
3. **Outfit-created revision race:** slot writes keep the lock through `GET /club/avatar`. Only the revision is adopted when the saved appearance still matches the baseline; draft edits survive. Failed refreshes leave synchronization pending, and Save cannot write with that unknown revision.
4. **Stale parent revision after reopening:** every avatar Save performs a guarded preflight read, so a parent snapshot from before an outfit-created profile row cannot send revision 0 blindly. Python's revision-checked PUT remains the final authority. A different saved appearance is reported as a conflict rather than silently overwriting it; leave and return to Profile after discarding to reload it.
5. **Ambiguous outfit-write failures:** even a rejected slot request may have committed before losing its response, so it still attempts revision synchronization. Outfit listings reload after an attempted mutation. Read-only code decoding does not unnecessarily refresh revisions.
6. **Wrong Undo baseline after Save:** success replaces both draft and saved baseline with the server result. Later Undo retains the new revision and saved look. Failed saves retain the draft and show their error in the fixed footer.
7. **Outfit-code truncation:** removed the old 40-character entry limit and guessed minimum length. Current 44-character version-6 codes and future codes reach the existing server decoder unchanged except the existing trim/uppercase behavior.
8. **Empty catalog crashes:** randomization no longer dereferences missing items/colors; incomplete top/bottom catalogs cannot produce an invalid dress mixture. Items without colors cannot be selected; unknown icon keys use the existing initial-letter fallback.
9. **Late save callback:** a result from a Studio instance that the parent has already unmounted cannot notify a later opening.

## API / schema / shared-contract impact

None. No backend, `look.ts`, renderer, assets, API client/types, navigation, design tokens, build configuration or dependencies were edited. No migration. Saved outfits still exclude height, pose and revision; applying them preserves owner height and pose. The four-accessory ceiling is the existing API rule, not an assumed catalog item count.

Optional requests for Claude Code, **not implemented contract changes**: a catalog maximum-accessories field and labeled accessory-point objects would allow future limit/label changes without updating the UI. Starting-look entries currently have no icon field; they use label initials rather than guessed asset IDs. Add an optional icon field if preset illustrations are desired. The current slot semantics and Appearance fields remain the existing typed API contract.

## Actual tests and results

From `apps/client`:

- `npm run typecheck && npm run lint && npm test` — executed. Typecheck passed; lint exited 0 with **24 existing warnings, zero errors**, all outside the task's Studio files. `npm test` exited 1: **17 test files passed, one failed** (`tests/api.test.mjs`). The isolated runner summarizes files in this sandbox.
- `node --test --test-isolation=none tests/*.test.mjs` — **85 passed, one failed, 86 total**, exit 1. The only failure is `real localhost HTTP round trip sends login JSON and authenticated filters` at `tests/api.test.mjs:156`: `listen EPERM: operation not permitted 127.0.0.1`. No tests were skipped or changed to hide it. Full output: `/tmp/avatar-studio-ux/tests.log`.
- `node --test --test-isolation=none tests/avatar-studio*.test.mjs` — **16/16 passed**, exit 0.
- `./node_modules/.bin/eslint src/avatar/AvatarStudio.tsx src/avatar/studio` — passed without warnings, exit 0. Final `npm run typecheck` also passed after the final source edits.
- `npm run export:web -- --output-dir /tmp/avatar-studio-ux/web-final` — passed, exit 0. Final export log: `/tmp/avatar-studio-ux/export.log`. Disposable web output is in `/tmp`, not a deployed or running preview.
- `node e2e/avatars.mjs` — attempted, exit 1 before app assertions. Required Edge executable `/opt/microsoft/msedge/msedge` is absent. No demo login or relationship/data mutation ran.
- Installed Playwright Chromium fallback launch — attempted, exit 1 before page creation: `sandbox_host_linux.cc:41`, `shutdown: Operation not permitted`. No browser assertions or screenshots could run. No browser installation was attempted.

Other checks:

- `python3 scripts/check_scope.py --owner social --base origin/main` — exit 1 against **4,909 changed paths in the existing mixed workspace**, with unapproved shared/out-of-scope changes. This does not certify the whole workspace. No exemptions, ownership-policy changes or misleading base were used. Log: `/tmp/avatar-studio-ux/scope-final.log`.
- Self-review of the task's snapshot diff and new files; source trailing-whitespace check — passed. No separate agent review was requested, consistent with the existing decision to avoid additional agents. Task diff: `/tmp/avatar-studio-ux/studio.diff`.

## Not run / remaining acceptance

- **Not run:** rendered Studio at 320/390/1280px, browser focus/scroll assertions, native iOS/Android, physical touch, keyboard/safe-area checks, screen reader, large text, visual acceptance and backend tests. Browser launch was blocked; Python behavior was unchanged.
- Outside this sandbox, open Profile → Customize avatar at narrow and wide widths. Confirm preview/tabs/actions stay fixed while only options scroll; test the last item/color in every category, optional-item toggles, empty catalogs, pose/random/reset, Save success/error, Undo, every dismissal route, Keep editing and actual Discard.
- Use synthetic test data to save the first outfit before the first avatar save, retry after a failed revision refresh, paste a current 44-character code, and double-click Save. Verify a saved avatar remains clean and later Undo restores that save.
- Review native modal focus restoration and screen reader announcements on devices. These behaviors are implemented but have no rendered/device verification here. On very short keyboard/landscape viewports the preview compresses to preserve fixed actions; visually assess that tradeoff.
- `apps/client/e2e/avatar-lobby.mjs` is outside the allowed paths and was not edited or run. Its old assumption that Save immediately closes the Studio requires an integration update by Claude Code: await “Avatar saved.” and explicitly Close before continuing. Do not mistake the required `avatars.mjs` photo-reader check for Studio acceptance coverage.
- No project Python-percentage or grading compliance claim is made. This is the specifically authorized client-only slice; the grading definition remains a human/TA follow-up.

## Security/privacy notes

No access-control or authentication changes. Existing authenticated APIs enforce all catalog IDs, layering, accessory capacity and optimistic revisions. Exact height remains owner-only and never enters shared outfit payloads. No private DB/media, credentials or source URLs were copied, logged or sent to external services. No new paid/cloud dependency.

## Prepared PR description

**Title:** Keep Avatar Studio preview and save actions reachable

Avatar customization previously scrolled the preview and Save button out of view, and profile refreshes could replace a draft while editing. Keep the preview, catalog tabs and Save/Cancel/Undo fixed around one option scroller, add compact responsive grids and a discard guard, and show persistent save feedback. Serialize avatar/outfit operations, synchronize revisions before saves and retain drafts through failures; accept complete versioned outfit codes.

Typecheck, task-scoped lint, all 16 Studio regression tests and a disposable web export pass. Full lint has 24 unrelated warnings. The full Node suite has 85/86 passing; its localhost HTTP test is blocked by sandbox socket permissions. Browser checks cannot launch Edge/Chromium here; narrow/mobile/accessibility visual acceptance remains pending. No API/schema/dependency changes. Review only the eight task files; the workspace contains extensive unrelated work. No commit, stash, reset, checkout, branch switch, push or merge was performed.
