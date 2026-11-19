# FOOD-M2A-DRAFT-FIX-001 Handoff — preserve selections on invalid prices

**Owner / Agent:** Codex Lead, temporary Food ownership exception\
**Branch:** feature/food-discovery-sorting, HEAD c9ceeb913ed1f4771fef52b2544ce46ec6950c87\
**Assignment:** Product Owner's direct quota-exhaustion correction instruction; no GitHub Issue\
**Date:** 2026-10-11\
**Status:** Ready for Review; correction TECHNICALLY ACCEPTED by Lead QA

## Summary

Category and sort handlers previously changed selected controls before validating
the current price draft. A rejected draft therefore showed a selection that was
not applied to the displayed dishes. Validation now precedes committing category,
sort and applied filters together. Invalid drafts retain selections, dish order,
count and page, show the existing validation message and issue no dishes request.
Valid category/sort actions still apply the current draft and reset pagination.

## Changed files

- `apps/client/app/(tabs)/index.tsx`: six added / five removed lines relative to
  the preserved uncommitted M1 baseline; selected state commits inside the
  successful validation path, including the All category action.
- This handoff and `docs/PR_FOOD_M2A_DRAFT_FIX_001.md`.
- Lead-owned `scripts/food_m2_browser.mjs`: Food regression assertions for eight
  invalid-input actions at each of three widths. No new dependency/helper layer.
- Lead coordination, QA and integration preparation documents; ignored evidence,
  retained exports, isolated temporary SQLite/media and screenshots.

## API / schema / shared-contract impact

None for this correction. Existing Food M1 API/types/OpenAPI changes are preserved,
not newly authorized or rewritten. No backend, Auth, Social, Together, Profile,
Planner, migration, shared hook/component, build or permission setting changes.

## Actual tests and results

All commands exited zero. Backend cwd: `D:/NTHU-BITE/backend`;
client cwd: `D:/NTHU-BITE/apps/client`. Python executable:
`D:/NTHU-BITE/backend/.venv/Scripts/python.exe`.

- `python -m pytest tests/test_food.py -q -p no:cacheprovider --basetemp D:/NTHU-BITE/.cache/food-m2/draft-fix-001-checks/pytest-food`: 24 passed.
- `python -m pytest tests -q -p no:cacheprovider --basetemp D:/NTHU-BITE/.cache/food-m2/draft-fix-001-checks/pytest-suite`: 127 passed.
- `python -m ruff check app tests --no-cache`: passed.
- `npm.cmd test`: 40 passed; `npm.cmd run typecheck` and `npm.cmd run lint`: passed.
- `npm.cmd run export:web -- --output-dir artifacts/food-m2-web`: passed;
  accepted export embeds `http://127.0.0.1:8765/api/v1`, using
  `EXPO_PUBLIC_API_URL` and a fresh isolated TEMP/TMP. Prior exports retained.
- Lead cwd `.local/worktrees/lead-social`, the same Python executable:
  `-B scripts/food_m2_browser.py --food-root D:/NTHU-BITE --api-port 8765 --web-port 8766 --draft-only`:
  nine groups passed, including 24 rejection scenarios at 320/390/1024.
- Same browser command without `--draft-only`: all 24 baseline groups passed.
  Sorting, combined filters, search, no-match, pagination/reset, validation,
  injected API error/retry, keyboard focus and horizontal overflow verified.
- Zero browser runtime errors or unexpected network failures. Screenshots at all
  three widths reviewed. Both runs report protected source/Git unchanged during
  execution and owned servers stopped.

Fresh pytest basetemps were absent and resolved under Food cache before use.
Tests obtain SQLite engines from `tmp_path`; default DATABASE_URL was memory-only
and media/TEMP/TMP isolated. The one existing Starlette/AnyIO deprecation remains.

Evidence: `.cache/food-m2/draft-fix-001-checks/`, draft browser
`.cache/food-m2/browser-c9cbedbb6b0a46d480593ee33fbee883/`, baseline browser
`.cache/food-m2/browser-d31c4b3962274c0aa1e4da355a485fa8/`. Detailed Lead audit:
`.local/worktrees/lead-social/.cache/food-draft-fix-001/`.

## Known problems / incomplete criteria

This accepts the assigned invalid-price correction, not all of Food M2A.
Original combined API/tie-boundary coverage, deliberately delayed rapid-change
stale-response checks and combined Food/Social candidate verification remain.
Physical phones, screen readers and native-platform interaction checks were not
run. Shared button selected-state accessibility and Auth's pre-existing schema
0004 health expectation against backend 0005 remain separate owner findings.

## Integration notes and next agent instructions

AGY returned quota 429 on its prior single M2A launch; no retry was made here.
Before this exception, AGY process inventory was empty and delegation lock absent.
Product Owner explicitly authorized only this correction in the Food worktree.
The exception is now closed: Food implementation ownership remains with AGY,
which may resume only when available, with the original bounded continuation.
Preserve this correction and M1's dirty baseline; do not reimplement the fixed bug.
See Lead `docs/tasks/FOOD-M2A-CORRECTION-001.md` for remaining scope.

Social provisional acceptance and its existing evidence remain preserved. No
commit, merge, push, reset, clean, shared service or live migration was performed.

## Security/privacy notes

Only disposable SQLite/media, synthetic DEMO dishes and temporary test accounts
were used. Harness services bind owned loopback 8765/8766; Social 8767/8768 are
untouched. Persistent data/configuration and protected files are audited against
the initial baseline. No authentication or authorization behavior changes.
