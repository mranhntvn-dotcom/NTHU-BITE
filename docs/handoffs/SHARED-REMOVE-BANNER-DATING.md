# SHARED-REMOVE-BANNER-DATING Handoff — retire banners and dating

**Owner:** shared, Social and Together (leader-approved direct assignment)
**AI agent:** Codex
**Branch / Issue:** `agent/codex-task`; no Issue supplied; not pushed
**Date:** 2026-11-12
**Status:** Ready for Review (integration limits below)

**Scope / base:** task changes start at `ed29ea5`, after the requested fast-forward
from `agent/claude-task`. Scope gate uses `origin/main`, without exemptions.
**Approval:** [task prompt](../agent-prompts/CODEX-REMOVE-BANNER-DATING.md) and
[leader decision](../../DECISIONS.md#web-feedback-round-boxes-feed-table-privacy-friends-dating-and-banner--2026-11-12).
The user additionally approved dating-only guards in `together/meals.py` in this session.

## Summary and changed files

- Profile/person routes: remove banner loading, editor, playback and reserved layout;
  identity starts at the top. Delete unused `src/profile/Banner*`, `bannerFiles*`,
  `bannerLayout.ts`; `ProfileBento.tsx` had no banner use and needed no change.
- Delete `app/match.tsx`, `SwipeTogether`, `MatchingSetup`, `MatchMoment`;
  remove unused banner/dating API calls/types. Preserve catalog use by table/friend chat.
- Chat removes matching cards, reveal/unmatch and meal-date actions; existing table
  and friend meal/chat flows remain. Historical dating conversations retain text chat.
- Club `presentation.py` retains the banner model and canonical Social totals;
  all banner read/write/file routes now return authenticated 410. Delete unused
  `banner_media.py`, banner limits, and the larger body-limit override.
- Together `matching.py`/`swiping.py`: profile, discovery, swipe, unmatch and queue
  writes return authenticated 410 before obsolete request-body validation.
- `meals.py`: dating proposals, RSVP and attendance return 410 after membership
  checks; outsiders still get 404. Table/friend writes and authorized history reads remain.
- Update affected backend/client tests, retaining privacy and ranking coverage;
  seed historical matching fixtures without retired API writes. Remove obsolete
  banner/dating browser tests and the avatar-lobby dating navigation check.
- Update API sections, mark both feature specs superseded, and add this index entry.

## API / database / privacy

No migration, database deletion, saved-data upgrade or media cleanup. Existing
banner files/rows and dating history stay stored; banner bytes cannot be served.
Matching GET routes and private-photo authorization remain as permitted by the task.
The normal 7 MB request ceiling still returns 413 before handling oversized writes.
No credentials, private production database or media were used by the tests.

## Actual checks

- Focused retirement suite: **25 passed** (first observed **19 failed, 6 passed**).
- Full backend `../.venv/bin/python -m pytest -q`: **570 passed, 1 warning**
  (161.45 seconds; dependency deprecation warning).
  First full run: 569 passed, 1 failed (incomplete historical avatar fixture);
  corrected fixture then passed its focused regression.
- Backend `.venv/bin/python -m ruff check backend/`: **passed**.
- Client `npx tsc --noEmit`: **passed**.
- Client `node --test tests/*.test.mjs`: **121 passed**.
- Requested `node --test tests/`: **failed**, Node 24 treats `tests/` as a module;
  the passing glob above is the repository's configured `npm test` command.
- Client `npx eslint .`: **failed**, 14 errors / 17 warnings; errors are in untouched
  `e2e/in-process-transport.mjs`, `e2e/social-v2.mjs`, `metro.config.cjs`, and
  `tests/image-policy.test.mjs` (`Buffer` / `__dirname` globals).
- Scope: **failed** against `origin/main` (4,566 inherited/current changed paths),
  including shared and Social files. No policy, exemptions or base changes made.
- Diff whitespace checked with `core.whitespace=cr-at-eol` for existing CRLF files.
- Logs: `.cache/SHARED-REMOVE-BANNER-DATING/` (ignored).

## Integration / remaining checks

`TableLobby.tsx` deliberately still links to `/match`: Claude's parallel work must
remove the heart button before integration. Do not ship that unresolved link.
Manual browser/native UI, exports and device checks **not run**. No push or merge.
Local dependencies were installed from existing manifests using Python 3.13.15;
no manifest/lockfile changes. Human cross-owner review is still required.

## Prepared PR description

Remove profile banners and dating UI per the 2026-11-12 leader decision. Retire
banner reads/files and dating writes with 410 while preserving stored history,
canonical social totals, and table/friend chat and meals. Validation and integration
limits are recorded above; coordinate Claude's TableLobby removal before merging.
