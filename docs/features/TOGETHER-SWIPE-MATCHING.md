> Superseded by the [2026-11-12 leader decision](../../DECISIONS.md#web-feedback-round-boxes-feed-table-privacy-friends-dating-and-banner--2026-11-12): this feature is removed; existing data is preserved.

# Together replacement: dating through shared meals

Date: 2026-10-29. Direct user assignment; no GitHub Issue supplied.
Task reference: TOGETHER-SWIPE-MATCHING, a local documentation identifier.
Status: implemented and verified on disposable data; see the
[handoff](../handoffs/TOGETHER-SWIPE-MATCHING.md) for actual evidence and limitations.

## Confirmed direction

The user requests rebuilding Together with Tinder-style matching, clarifies that
the purpose is dating in the style of finding a meal companion, and selects
replacing the entire Together interface with matching and chat while retaining
existing data. These product and interface choices are confirmed.

The user subsequently approves the remaining plan and explicitly adds structured
shared-meal appointments and a substantial matching algorithm. This is direct
High-impact implementation authorization for the coordinated paths below. No new
permission request for the already approved plan is required. Human cross-owner
review remains required before integration; no push, merge or deployment is
requested. Existing unrelated work and saved data must be preserved.

## Existing implementation and constraints

- The workspace is on feature/accounts-together-reform at HEAD
  46b1f797614ab04d966f4d207de28013ec5ea970, with extensive existing tracked and
  untracked work. Do not switch, reset, stash, overwrite or broadly stage it.
- TogetherScreen renders TogetherHub, legacy meal invitations, flames and the
  meal timeline. TogetherHub combines automatic matching, friends and groups.
- matching.py explicitly forbids candidate browsing. It automatically pairs
  eligible queued users using food similarity and mutual age/gender filters.
  MatchSlot.user_id permits only one active automatic match per user.
- Matching photos currently require ownership or authorized conversation access.
  Pre-match card readership needs new explicit consent and access checks.
- Existing chat, private media, notifications, match reveal receipts, follow/block
  policy, catalog preferences and SQLite transaction helpers can be reused.
- End connection currently creates a Social restriction, ends follows/streaks
  and affects shared groups. It is not suitable as an ordinary Unmatch action.
- Existing migrations reach 0011 in this working tree. Confirm the actual
  migration head and integrator ordering before allocating a new revision.

## Approved experience

Keep the Together route and five-tab structure. Replace the Together screen with
three internal views: Browse, Matches and Messages. English interface text remains
required. The dating context should be explicit during setup; food preferences
and an invitation to share a meal give the experience its NTHU BITE character.

1. Setup: edit the existing matching-specific photo, bio, age/gender preferences
   and food favorites. Explicitly opt into dating discovery and sharing the card
   with eligible signed-in matching participants. Existing profiles start hidden
   until this new consent is given. Reuse the existing adult eligibility policy;
   self-reported age is not identity or student verification.
2. Browse: show one eligible card at a time, with its photo, display name, age,
   bio and shared food interests. Swipe right/Like or left/Pass; provide labeled
   buttons for equivalent keyboard, screen reader and reduced-motion use.
3. Like: persist interest privately. A one-sided Like neither creates a chat nor
   tells the recipient who liked them. Pass removes that candidate from this
   viewer's subsequent deck. The first release has no automatic reset or
   undo of decisions; future reconsideration needs a separate product decision.
4. Match: only two persisted Likes create a new active match, its conversation
   membership and notifications. Both users can hold multiple matches. Repeated
   or concurrent requests must create exactly one active match for the pair.
5. Matches/Messages: show new matches, existing authorized dating chats, unread
   state and an explicit route into text chat. The initial replacement does not
   expose groups, Bibi, Secret Menu, tickets, Our Table, legacy check-in, Memories
   or flames in Together or in its matching chat view. Structured meal dates are
   part of the core replacement: choose a canteen, optional shop/dish, future
   Taiwan-local time and note; the other participant accepts, declines or proposes
   a revised place/time. Both explicitly confirm actual attendance after the
   scheduled time. Reuse existing RSVP, revision, attendance and credit guards;
   never describe self-confirmation as GPS proof. Other features retain their rules.
6. Unmatch: either participant can close that matching conversation. Both lose
   access through matching reads/writes and the pair is excluded from rediscovery.
   This does not remove Social follows, create a Social restriction, leave groups
   or award/reset streak credit. Cancel pending/confirmed dates in that conversation
   while preserving their records. Existing Block remains a separate stronger action.
7. Discovery settings: pause/resume visibility and edit filters. Pausing removes
   pre-match card/photo access and new swipe eligibility, while preserving active
   matches and their authorized chats. No GPS permission or precise location is
   needed for this campus-first release.

The core interaction is informed by Tinder's public documentation, not a promise
to reproduce its proprietary ranking, commercial tiers or every product feature:
[Discovery](https://www.help.tinder.com/hc/en-us/articles/115003340963-Discovery-Settings),
[mutual matching](https://au.tinderpressroom.com/news?item=122562), and
[Unmatch](https://policies.tinder.com/web/safety-center/tools/unmatch/in/en/).

## Server and privacy contract

- Authentication supplies the acting user. Clients never supply trusted actor
  identity, match status, similarity score, notification time or creation time.
- Candidate selection uses opted-in adult matching profiles, mutual existing
  age/gender filters, current block/restriction checks and canonical food overlap.
  Preserve current exclusion of mutual-follow friends; exclude self, decided
  profiles, existing active pairs and unmatched pairs. Rank on the server with
  stable pagination; do not claim to implement Tinder's private algorithm.
- Card consent applies only to the matching-specific photo/bio/card fields.
  It grants no avatar, private Social, Passport or other profile permissions.
  Birth date, private preference filters, incoming Likes and exact location are
  not candidate response fields. Recheck permissions for photo requests even if
  a viewer already knows the URL; use the existing authenticated image endpoint.
- A swipe revalidates current discovery eligibility, consent, filters and access;
  loading a card earlier does not permanently authorize swiping or photo reads.
- Serialize reciprocal transitions through SQLite write transactions, persist a
  unique directed decision and a unique active unordered pair, and use retry-safe
  request handling. Do not introduce a global per-user match slot in the new flow.
- Unmatch terminates matching authorization even if the pair becomes mutual
  followers. Audit can_message, conversation creation/reuse, media, notifications
  and match receipts so a friendship fallback cannot reopen the closed matching
  conversation. Separate Social conversations keep their existing access policy.
- Hard blocks/restrictions override discovery, pending Likes, matches and media.
  Reconnection must not resurrect old matching consent or Likes automatically.

Implemented API surface under /api/v1/together/matching:

| Operation | Purpose |
| --- | --- |
| GET/PUT /discovery | Read/update own explicit visibility consent |
| GET /candidates?cursor=... | Eligible paginated cards and next cursor |
| POST /swipes | Target ID, Like/Pass and retry key; returns saved/matched state |
| GET /matches?cursor=... | Current active swipe-origin matches |
| POST /matches/{id}/unmatch | Retry-safe participant-only closure |

Reuse the existing matching profile/catalog and authorized chat APIs where their
contracts fit. Exact bodies, responses, pagination and error semantics are in
API.md and generated OpenAPI. Old queue writes return 410 Gone with an English
migration message. Queue callers, seed scripts and tests were inventoried together.
Preserve unrelated client method signatures and legacy read paths as approved.

## Data transition

Use an additive, forward-only migration for discovery consent, directed swipe
decisions and match-origin/pair-uniqueness metadata as needed. Preserve old tables,
photos, messages, meals, groups, streak events and saved accounts. Do not infer
mutual Likes from queue membership, prior matching or mutual follows.

Treatment of old automatic matches: retain their records and messages
as legacy connections; exclude them from the new swipe-origin Matches list and
preserve existing authorized reads outside the new Together surface. Do not
relabel them as mutual-Like dating consent. Their participants can enter the new
flow only after both opt in and provide fresh Likes. Prevent duplicate active
swipe matches and accidental reuse of a legacy conversation. This legacy policy was included in the plan accepted by the user.

Do not apply migrations to the saved database or perform destructive cleanup in this task. Verify upgrades on synthetic copies; coordinate a private backup
and saved-data rollout separately when the implementation is ready.

## Implementation paths and dependencies

| Area | Planned paths | Owner/review |
| --- | --- | --- |
| Matching logic/models | backend/app/modules/together/matching.py, community_models.py, community_schemas.py; focused new matching files if needed | Together |
| Access and chat | backend/app/modules/together/interface.py, community.py, experiences.py | Together; Accounts/Social policy review |
| Main screen | apps/client/app/(tabs)/together.tsx | Together |
| Setup, cards and lists | apps/client/src/components/TogetherHub.tsx, MatchingSetup.tsx, MatchMoment.tsx; focused new swipe components | Shared paths under current ownership map |
| Matching chat surface | apps/client/app/chat.tsx | Shared; preserve other entry-point behavior |
| Typed integration | apps/client/src/api/together.ts, client.ts | Shared |
| Schema/bootstrap | new backend/migrations/versions revision; model imports/bootstrap only if required | Shared/integrator |
| Regression | focused new backend matching tests; affected reform/experience/migration tests; client tests and browser workflows | Shared |
| Contracts/handoff | docs/API.md, SCHEMA.md, openapi.json, this specification and task handoff; DECISIONS.md for approved superseding policies | Shared; Together task docs |

Do not edit Auth/Social internals, shared tokens, tab layouts, build config,
dependencies or ownership policy unless the concrete implementation reveals a
required change and that additional scope is classified and approved. Reuse
Gesture Handler/Reanimated already installed, existing UI primitives and API
transport, existing local SQLite/media and REST polling. No external service,
paid API, photo generation or new infrastructure is proposed.

## Acceptance and validation plan

- One-sided Like/Pass never grants chat; reciprocal Likes create exactly one
  pair/conversation/notification set, including opposite simultaneous requests,
  retries and multiple independent matches for one user.
- Discovery opt-in, pause, eligibility changes, stale cards, blocked/restricted
  pairs, guessed photo URLs, private profiles and outsiders obey the full matrix.
- Unmatch denies old URLs, messages and receipts; friendship transitions,
  direct-conversation reuse and notification links cannot bypass closure.
- Upgrade synthetic populated 0011 data and a fresh database; preserve legacy
  rows/media references and ensure old consent is not silently expanded.
- Verify no automatic matching remains reachable via old queue callers and that
  old automatic matches are never displayed as new mutual-Like matches.
- Run focused and full backend API/regression tests plus Ruff; client tests,
  typecheck, lint, web export and rendered two/three-account browser workflows.
- Manually verify swipe interruption, accessible buttons, small screens, empty
  deck, transport failures, rapid taps and reduced motion. Native touch/keyboard
  acceptance needs actual iOS/Android evidence; web is not native acceptance.
- Run scripts/check_scope.py --owner together --base origin/main and report the
  mixed-workspace result honestly; do not change policy/base to conceal failures.

## Ranking design: meal-reciprocal-v1

This version is explainable Python ranking, not a learned prediction of romantic
success. No commercial AI, private chat analysis, photo attractiveness score,
popularity counter, incoming-Like boost or GPS tracking is used.

1. Apply mutual consent, adult age/gender filters, account existence and live
   block/restriction checks. Exclude self, friends, saved decisions and active or
   ended swipe pairs before scoring; relevance never relaxes these gates.
2. Build food vectors from canonical IDs and dish taxonomy, without inferring
   nonexistent dish/shop links. Weights: dishes 5, shops 3, tags 1.5, canteens 0.75.
   Bounded inverse document frequency discounts ubiquitous choices (multiplier
   1 to 2.5). Compute the harmonic mean of both preference-coverages, penalizing
   someone selecting everything merely to overlap with everyone.
3. Shrink sparse overlap toward a 0.25 prior using evidence/(evidence+4), counting
   dish/shop overlap as extra evidence. This prevents sparse evidence presenting
   as perfect compatibility; the value remains an ordering heuristic.
4. Combine food (0.55), shared weekly meal slots (0.20), TWD budget interval
   overlap (0.15) and stated dating intention (0.10). Renormalize only mutually
   supplied signals. Unknown schedule/budget or open intention is not a mismatch.
   Settings are optional and private. Meal slots are Monday through Sunday,
   three slots per day: breakfast, lunch and dinner, indexed 0 through 20.
5. Rerank using maximum marginal relevance against the previous four cards,
   subtracting 0.08 times food-vector cosine similarity, increasing to 0.20 for
   every fifth card. Use stable ID ties and store the ordered deck for 15 minutes.
   Each page revalidates current eligibility; refresh/settings changes replace
   the viewer's prior deck. Explain only genuine shared food interests on cards.

Weights are explicit versioned engineering parameters and need empirical tuning.
Synthetic tests cover symmetry, sparse confidence, broad-selection penalties,
known/missing schedule-budget-intent signals, canonical taxonomy, stable ordering
and pagination. No measured user conversion, fairness or romantic success claim
is made. Evaluate real usefulness later through consented student feedback.

## Extended implementation inventory

Additional necessary paths: existing MealPlanner and meal API consumption in
chat; backend/tests/test_swipe_matching.py; avatar regression's matching setup;
login's schema-health expectation; local migration/health/demo-account helpers
and their fixtures; the catalog importer's additive revision allowlist; browser
bridge interpreter override and the new swipe browser workflow. These are focused
integration changes required by schema 0012, not a new Auth/Food feature or a build
configuration change. Dependencies and lockfiles stay unchanged.

Approval record: on 2026-10-29 the user explicitly states, translated from
Vietnamese: include creating shared-meal appointments, make the matching algorithm
substantial, and the remainder is approved. This extends the prior reviewed plan
without re-opening settled product choices. Native release-device verification,
real student ranking evaluation and human integration review remain separate gates.
