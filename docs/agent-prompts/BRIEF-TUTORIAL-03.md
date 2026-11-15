# BRIEF-TUTORIAL-03 — Overlay survives Fast Refresh

**Task ID:** SHARED-TUTORIAL · **Branch:** `feature/tutorial` (dirty with this task's work: do not stash, switch or reset).

## Goal

In Expo web dev, after a Fast Refresh (saving `steps.ts` or `TutorialProvider.tsx`), the tutorial overlay sometimes disappears until a full page reload, even though `localStorage` still holds the step (e.g. `nthu-bite.tutorial.v1.<id>=4`). Find the root cause and fix it, without changing production behavior.

## Acceptance

- Root cause stated in one or two sentences in the handoff, backed by what you read in the code.
- After the fix, the provider never ends up with `progress === null` while signed in and storage holds a value, including when its `[userId]` effect is cleaned up and re-run without `userId` changing.
- Existing behavior kept: `begin()` for a new account must not be overwritten by a slow storage read (the `started` ref logic), and signing out still clears progress.

## Allowed files

- `apps/client/src/tutorial/TutorialProvider.tsx`

## Reuse

- The `[userId]` effect and `begin` in `TutorialProvider.tsx` (around lines 46-70). Note the cleanup `setProgress(null)` and the `started` ref.

## Hints (verify, do not trust)

- Fast Refresh re-runs effects (cleanup then setup) while keeping state and refs. The cleanup sets `progress` to null; if `started.current === userId` at that moment, the setup branch skips the read and nothing restores progress.
- A likely fix: clear progress only when the user actually changes (e.g. track the previous `userId` in a ref, or reset in the read path), and always re-read storage unless a `begin()` for this user happened after the last read.

## Steps

1. Read the effect and `begin`; write down the failure sequence.
2. Implement the smallest fix in `TutorialProvider.tsx`.
3. Run the checks.

## Checks

```bash
cd apps/client && npx tsc --noEmit && npx eslint src/tutorial && node --test tests/*.test.mjs
```

You cannot drive a browser; say the runtime check is left to the lead.

## Stop if

- The cause is outside `TutorialProvider.tsx`, or no plausible cause is found after reading: report findings, change nothing.

## Handoff

Replace the Fast Refresh line in Not verified of `docs/handoffs/SHARED-TUTORIAL.md` with the root cause and fix (or the finding if you stopped).

## Depends on

BRIEF-TUTORIAL-02 (same file; run after it).
