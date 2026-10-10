# Product Scope and Acceptance Criteria

## Product summary

NTHU BITE helps NTHU students **discover meals**, **plan within a budget**, **share food moments**, **check in together**, and **remember shared experiences**. Target initial users: NTHU students, especially newcomers. MVP demo runs over the same local network against one FastAPI server.

## Layer 1 — Core MVP (committed)

| Feature | Owner (provisional) | Minimal observable acceptance criteria |
|---|---|---|
| Accounts / Profile | B | Register/log in/log out; user IDs stable; password not stored in plaintext; profile visible; unauthorized requests denied |
| Discover | A | Display canteens/dishes/prices from DB; search and filter; correct empty/error/loading states |
| Planner | A | Budget/preference inputs; Python algorithm returns affordable valid options or explicit no-match; test boundary cases; no fabricated nutrition claims |
| Social | B | Create image post with caption and optional dish/canteen reference; list feed; list user's posts; owner-only edit/delete if offered |
| BITE Together | C | Invite/accept or both confirm; request GPS when available; manual fallback when needed, labeled; backend prevents unilateral completion/duplicate submissions; visible session history |
| Shared Memories | C | Attach photos/captions to completed session; participants can view; nonparticipants blocked; edit policy **OPEN** |
| Together Streak | C | Pair-specific credit: +1 per qualifying meal, at most 3/day (Taiwan time), >=3h between credits, 72h continuity; recovery 2/month/streak within 48h grace, one-tap + valid check-in; concurrency-safe backend tests |

> **Scope control:** A feature that meets acceptance criteria and runs with other features is more valuable than a polished isolated prototype.

## Layer 2 — High-value extensions (only after dependent core paths work)

Likes, comments, friends system, XP/levels, Food Passport, achievements. Turn each into a separately estimable Issue; no guarantee all reach final demo.

## Layer 3 — Experimental/future

Food Quests, Food Wrapped, BITE Pet, group check-ins, richer notifications/real-time. **AI Food Lens is out of scope**; do not reintroduce it without explicit approval.

## Scope and rollout gates

- **2026-10-31 proposal:** believable scope, module boundaries, data strategy, division of work and timeline.
- **2026-11-24 first pitch:** strive for a running representative slice across food, users and social/Together, not screenshots only.
- **2026-12-13 suggested feature freeze:** prioritize integration, fixes, privacy and demo rehearsal; leader may adjust.
- **2026-12-27 final demo:** full integrated demo on at least two user accounts/devices, with recovery path for network failures.

## Feature specification rule

Before coding each feature, record: user journey, input/output, validation, permissions, acceptance criteria, edge cases, dependencies, API/schema changes, testing approach. Use GitHub Issues; do not try to perfect every future feature spec upfront.

## Core product constraints

- Privacy by default for Together and Memories; do not expose raw GPS or private media publicly.
- No background location tracking required for MVP.
- Manual fallback is a *labeled confirmation mode*, not GPS validation.
- Avoid nutrition facts/calories without provenance and clear uncertainty.
- Test streak logic against device-time manipulation, duplicate submits, multiple meals/day, month rollovers and simultaneous actions.
- Preserve >=50% Python coursework requirement: measure against course's actual rules and confirm with TA; TypeScript frontend is needed but don't assume file counts equal accepted grading metrics.
