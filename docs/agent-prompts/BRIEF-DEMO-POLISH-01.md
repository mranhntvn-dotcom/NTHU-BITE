# BRIEF-DEMO-POLISH-01 — Questions and polls go to the campus by default

**Task:** DEMO-POLISH (leader request 2026-11-20 after a browser dry run of the pitch demo). Branch `feature/demo-polish`.

## Goal
In the dry run a new user tapped "Ask the campus", wrote a question and published it as **Only me**, because the composer starts from the account default `private`. Nobody (and no demo bot) can see it. Also the post card says "1 comments".

## Acceptance
- Opening the composer as **Question** or **Poll** preselects **Community** (`public`).
- **Meal blog** keeps today's behaviour: start from `state.user.preferences.default_post_visibility ?? 'private'`.
- Switching purpose moves the audience to that purpose's default **only while the user has not tapped an audience chip yet**. Once they tap one, their choice stays for every purpose.
- The post card comment button reads `1 comment` for one, `N comments` otherwise (0 included).
- No server, API, type or preference change.

## Allowed files
- `apps/client/src/components/PostComposer.tsx`
- `apps/client/src/components/PostCard.tsx`
- `docs/handoffs/DEMO-POLISH.md` (create; your own section only)

## Reuse
- Audience state: `apps/client/src/components/PostComposer.tsx:20`; purpose buttons around line 51; the audience chips further down in the same file.
- Comment label: `apps/client/src/components/PostCard.tsx:97`.

## Steps
1. Add a small helper in PostComposer: `defaultAudience(purpose)` → `'public'` for question/poll, else the preference fallback above.
2. Initial state uses `defaultAudience(initialPurpose)`. Track `audienceTouched` (set true in the audience chip handler). On purpose change, if not touched, set audience to `defaultAudience(next)`.
3. Fix the pluralisation in PostCard.
4. Run checks, write the handoff section.

## Checks
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/components/PostComposer.tsx src/components/PostCard.tsx`
- `cd apps/client && PATH=../../.venv/bin:$PATH npm test` (the avatar tests need the repo `.venv` Python)

## Stop if
- The audience chips are shared with another screen in a way that would change its behaviour.
- A test asserts the old `private` default for questions.

## Handoff
`docs/handoffs/DEMO-POLISH.md`, section "01". **Depends on:** none.
