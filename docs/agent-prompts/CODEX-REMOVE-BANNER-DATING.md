# Codex task: remove the profile banner and the dating feature

You are Codex. Task id `SHARED-REMOVE-BANNER-DATING`, leader-approved 2026-11-12 (direct assignment,
no Issue number). Read the newest entry of `DECISIONS.md` ("Web feedback round ... 2026-11-12") first.
Claude Code works in parallel on Feed, Table privacy, friends and sheets in another worktree. This
task is **deletion only**: smallest correct diff, no new features, no refactors.

Work on your current branch `agent/codex-task` in `/media/karl-kulus/Data/BITE-codex`.
Before starting: `git merge --ff-only sprint/2026-11-12` (or report why it fails). Commit when done; do not push.

## Part A: profile banner (UI + retire API)
- Client: remove the banner from Profile and person pages: `apps/client/app/(tabs)/profile.tsx`,
  `apps/client/app/person.tsx`, `apps/client/src/profile/Banner*.tsx`, `bannerFiles*.ts`, `bannerLayout.ts`,
  banner calls/types in `apps/client/src/api/presentation.ts`, and any banner use in
  `apps/client/src/profile/ProfileBento.tsx`. Layout must still look intentional without the banner
  (the display-name area simply starts at the top). Delete files that become unused.
  `NotificationProvider.tsx` "banner" is an in-app toast, **not** this feature: leave it alone.
- Backend (`backend/app/modules/club/presentation.py`, `banner_media.py`, `app/core/image_policy.py`,
  `app/core/body_limit.py`): `PUT /club/banner`, `PATCH /club/banner/focus`, `DELETE /club/banner` return
  **410** with a short English message; `GET /club/banner`, `GET /club/profiles/{id}/banner` and
  `GET /club/banners/{version}/{asset}` return 410 too (files are no longer served). Remove the banner
  10 MB body-limit special case. **Keep** the `profile_banners` table and model (no migration).
  Keep the "canonical social totals" part of `presentation.py` working.

## Part B: dating (UI + retire writes)
- Client: delete `apps/client/app/match.tsx`, `src/components/SwipeTogether.tsx`, `MatchingSetup.tsx`,
  `MatchMoment.tsx` and their API calls/types in `src/api/client.ts` / `src/api/together.ts` if unused.
  In `apps/client/app/chat.tsx` remove dating-only entry points so the remaining chat still works for
  tables and friends. **Do not edit `apps/client/src/components/TableLobby.tsx`** (Claude removes its heart
  button). A stale `router.push('/match')` there is expected until Claude's merge.
- Backend (`backend/app/modules/together/swiping.py`, `matching.py`): write endpoints
  (`PUT /discovery`, `POST /swipes`, `POST /matches/{id}/unmatch`, `PUT /matching/profile`, queue writes)
  return **410**; read endpoints may stay or return 410, your call, keep it minimal. Meal-date writes that
  belong only to dating also return 410. Existing rows stay as history; no migration.

## Tests and docs
- Update/remove backend tests and client tests that cover banner or dating so they assert 410 instead.
  Keep every other test green.
- Update `docs/API.md` sections, mark `docs/features/SHARED-PROFILE-BANNER.md` and
  `docs/features/TOGETHER-SWIPE-MATCHING.md` as superseded (one line at the top, link to DECISIONS).
- Create `docs/handoffs/SHARED-REMOVE-BANNER-DATING.md` (under 80 lines) and add one line to
  `docs/handoffs/INDEX.md`.

## Checks (report real output, say what you did not run)
`cd backend && ../.venv/bin/python -m pytest -q` (or `backend/.venv`), `cd apps/client && npx tsc --noEmit`
and `npx eslint .`, `node --test tests/`. Do not touch files outside this list without asking.
Your weekly budget is low: no exploratory reading beyond what the task needs.
