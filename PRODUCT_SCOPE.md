# Product Scope and Acceptance Criteria

## Product summary

NTHU BITE helps NTHU students **discover meals**, **plan within a budget**, **share food moments**, **check in together**, and **remember shared experiences**. Target initial users: NTHU students, especially newcomers. MVP demo runs over the same local network against one FastAPI server.

> **Latest visual direction, 2026-10-11:** No green; all screens adopt Instagram-inspired white/black styling. Earlier app references below describe functional hierarchy. See [UI-INSTAGRAM.md](docs/features/UI-INSTAGRAM.md).

## Layer 1 — Core MVP (committed)

| Feature | Owner (provisional) | Minimal observable acceptance criteria |
|---|---|---|
| Accounts / Profile | B | Register/log in using username and password only; log out; stable user IDs and secure passwords; edit profile; choose/preview/upload/replace/remove own avatar with fallback and authorized media access |
| Discover | A | ShopeeFood-inspired food discovery: prominent search, category/filter chips, photo-led dish/venue entries with TWD prices; DB-backed filters and loading/empty/error states; source-backed imagery or honest placeholders |
| Planner | A | MyFitnessPal-inspired daily plan: budget/preferences, Python affordable options or explicit no-match, select a plan for a day, display planned energy and protein/carbohydrate/fat totals with per-meal details, units, provenance and missing-data states |
| Social | B | Instagram-inspired author/photo/caption feed; Private/Friends/Community audiences; own, following, friend and community feeds; owner-only delete/audience change; Community requires BITE login and is not verified NTHU membership |
| Friend / Follow | B | Personal code/QR; reciprocal Friend requires recipient acceptance; reject/cancel/unfriend/block; independent one-way Follow for Community posts; reciprocal follows never create Friend |
| BITE Together | C | Accepted Friend required for invite/accept/confirm; both confirm; GPS/manual labels; no unilateral/duplicate completion; original participant-only history and cancellation; streak rules retained |
| Shared Memories | C | Add contributions to completed sessions; current Friend AND original session participation required for list/add/image; contributor attribution; unfriend/block revokes album access while retaining data; edit/delete policy **OPEN** |
| Together Streak | C | Pair-specific credit: +1 per qualifying meal, at most 3/day (Taiwan time), >=3h between credits, 72h continuity; recovery 2/month/streak within 48h grace, one-tap + valid check-in; concurrency-safe backend tests |

> **Requirement update, 2026-10-11:** The leader requested the new interface
> direction, Profile avatar and daily Planner nutrition. These are target
> acceptance criteria, not a claim that the current implementation meets them.
> See [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) and
> [UI-REFRESH.md](docs/features/UI-REFRESH.md) for the detailed work breakdown,
> dependencies, review gates and tests.

## Layer 2 — High-value extensions (only after dependent core paths work)

Likes, comments, XP/levels, Food Passport, achievements. Friend/Follow moved into
the explicitly assigned slice on 2026-10-11; see
[FRIENDS-SOCIAL.md](docs/features/FRIENDS-SOCIAL.md). Other items require separately
estimable tasks; no guarantee all reach final demo.

## Layer 3 — Experimental/future

Food Quests, Food Wrapped, BITE Pet, group check-ins, richer notifications/real-time. **AI Food Lens is out of scope**; do not reintroduce it without explicit approval.

Actual Locket-style home-screen widgets/photo delivery and Food Wrapped are not
implemented. Product positioning and proposed pilot are in
[PRODUCT_STRATEGY.md](docs/PRODUCT_STRATEGY.md); that analysis does not approve
public deployment, analytics or contact with student organizations.

## Scope and rollout gates

**2026-10-14 leader clarification:** Proposal on **31/10** targets **50% Core MVP**;
**24/11** is the integrated MVP first pitch; final remains **27/12**, correcting
the briefly mentioned 27/11. [ROADMAP.md](docs/ROADMAP.md) proposes measurable gates
and an extension/freeze/rehearsal schedule. No current completion percentage is
asserted. Existing feature acceptance criteria and OPEN product decisions remain.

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
- Daily nutrition describes the selected **planned** meals, not recorded intake;
  missing nutrients must not appear as zero or as complete daily totals. Nutrition
  aggregation remains server-side. Goals/intake logging are separate OPEN scope.
- Test streak logic against device-time manipulation, duplicate submits, multiple meals/day, month rollovers and simultaneous actions.
- Preserve >=50% Python coursework requirement: measure against course's actual rules and confirm with TA; TypeScript frontend is needed but don't assume file counts equal accepted grading metrics.
