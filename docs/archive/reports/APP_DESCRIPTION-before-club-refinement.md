# NTHU BITE - comprehensive application description

> **Discover. Eat. Connect. Remember.**
>
> "What should I eat at NTHU today, within my budget, and who can join me?"

| Attribute | Description |
| --- | --- |
| Users | NTHU students, especially newcomers and nearby friend groups |
| Purpose | Food discovery, meal planning, connections through shared meals |
| Client | Expo + React Native + TypeScript; iOS, Android, Web targets |
| Backend | Python FastAPI modular monolith; REST/OpenAPI |
| MVP storage/operation | SQLite/private images on a local server; LAN; no paid cloud dependency |
| Team | Three teammates, each owning a full-stack area |
| Milestones | 31 October 2026 Proposal; 24 November 2026 first pitch; 27 December 2026 final |
| Original inspection | 14 October 2026, `a700d9e`, `team/development-baseline` |
| English edition | 15 October 2026, SHARED-ENGLISH-DOCS |
| Purpose | Product introduction, Proposal support, onboarding, feature analysis |

## Authority and reading guide

This aggregate description does not replace [DECISIONS](../../../DECISIONS.md), [PRODUCT_SCOPE](../../../PRODUCT_SCOPE.md), API/schema contracts, or task acceptance criteria. Distinguish **implemented code**, **agreed requirements**, **review/verification needed**, **OPEN decisions**, and **future proposals**. Code alone is not acceptance on every platform. Examples of people, meals, prices, and times are synthetic, not verified users/menus/research. Nutrition needs sources/servings; a plan is not consumption.

**Current V2 update:** `107e50b` published Social/Together V2 on 15 October 2026. [The V2 contract](../../features/SHARED-SOCIAL-TOGETHER-V2.md) and [handoff](../../handoffs/SHARED-SOCIAL-TOGETHER-V2.md) supersede original V1 observations. Source requires 0007. Current features include Question/Blog/Poll, likes/comments, camera-only new post photos, real avatar cropping, in-app notifications, and canteen-bound Together with two confirmations/two camera photos. GPS failure stays pending; no manual fallback. Explicit temporary dorm testing is labeled and retains provenance. First confirmation locks canteen changes; each person can select their own shop once after lock, even after completion. Historical V1 records remain; old pending invitations need cancel/reinvite; historical albums are read-only. Native camera/location code exists but hardware acceptance is separate. English is required for maintained docs/app interface text; no language switch is implied.

Numbered anchors retain the original document's structure. Historical observations and test counts remain dated evidence, not tests rerun for this translation.

## Contents

1. [Overview](#s01)
2. [Users and needs](#s02)
3. [Value and scope](#s03)
4. [Navigation](#s04)
5. [Accounts](#s05)
6. [Profile/avatar](#s06)
7. [Discover](#s07)
8. [Planner](#s08)
9. [Nutrition/daily plans](#s09)
10. [Social](#s10)
11. [Connections](#s11)
12. [Together](#s12)
13. [Memories](#s13)
14. [Streak/recovery](#s14)
15. [Journeys](#s15)
16. [Permissions](#s16)
17. [Architecture/data](#s17)
18. [API/errors](#s18)
19. [Security/privacy](#s19)
20. [Design/accessibility](#s20)
21. [Verification](#s21)
22. [Teamwork](#s22)
23. [Roadmap](#s23)
24. [Future/exclusions](#s24)
25. [OPEN/gaps](#s25)
26. [Demo/introduction](#s26)
27. [Glossary/references](#s27)

<a id="s01"></a>
## 1. Product overview

NTHU BITE helps students find food, manage a budget, plan meals, share moments, and maintain friendships through shared meals. Discover/Planner provide solo utility; Social/Together/Memories/streak add social context and history. The MVP supports a local multi-account demo without paid infrastructure or an already large network. Trustworthy real food data is still necessary to validate value beyond demos.

| Pillar | User question | Features |
| --- | --- | --- |
| Discover | What food suits me? | Catalog/search/filter/sort |
| Eat | Which combination fits my budget? | Planner/planned nutrition/daily schedule |
| Connect | Whom do I follow/invite? | Social/Friend/Follow/Together |
| Remember | What experiences do we share? | Memories/history/streak |

Intended chain: find food -> budget/plan -> share/connect -> invite/confirm -> capture memories -> maintain history/streak. Not every arrow is automated: Discover opens Planner or a dish-referenced Social composer. Original Together had no dish/venue/plan linkage; V2 adds canteen/shop context, not complete plan-to-session integration.

Differentiate through explainable Python budget combinations, separate content Follow and mutual Friend, server-controlled completion, private pair photos, and time/quota/recovery rules. These are product directions, not established market advantage, savings, or health outcomes.

<a id="s02"></a>
## 2. Users and needs

| Intended group | Need/value hypothesis |
| --- | --- |
| New students | Understand dining choices/prices and compare quickly |
| Budget-conscious students | Combine dishes within a total budget |
| Vegetarian/vegan users | Filter catalog classifications |
| Class/dorm friends | Invite familiar people and keep shared history |
| Food-content authors | Share food context with a selected audience |
| International/newly arrived students | Clear English interface and onboarding |

These are hypotheses, not interviewed/validated segments. Problems to investigate: decision overload, combined meal costs, photos without context, meals without shared records, and lightweight return motivation. Credit limits discourage meaningless repeat taps.

Synthetic example: Linh has NT$150 for two DEMO dishes, prefers rice, previews options, and saves tomorrow's plan. Later Linh invites an accepted Friend and both confirm/capture photos. Personal plans and Together are distinct; the app cannot infer they ate those dishes or spent NT$150.

<a id="s03"></a>
## 3. Value and scope

| Area | Outcome and limits |
| --- | --- |
| Accounts/Profile | Register/login/logout/name/bio/avatar implemented; originals owner-readable |
| Discover | Search/filter/sort implemented; dish images are placeholders |
| Budget Planner | Budget options implemented; optimization/nutrition quality needs review |
| Nutrition/daily plans |0006 implementation; provenance/retention/validation gaps |
| Social/Connections | Audiences/feeds/Friend/Follow/Block; V2 purposes/interactions; device QR not accepted |
| Together/Memories | V2 mutual confirmation/two photos, private history; on-site acceptance outstanding |
| Streak/recovery | Pair points/time/quota logic and tests; device rehearsal separate |

MVP exclusions: ordering/payment/delivery, verified NTHU membership, full offline sync, approved public deployment, inferred consumption/spend, AI Food Lens, complete chat/DM/Stories/livestream/widget/push delivery, administrator dashboard.

Completion means users accomplish tasks with correct information, understandable sharing, and recoverable errors. Screens alone are insufficient. Integrated acceptance requires multiple accounts and outsider denial. The50% Proposal target is a backlog goal, not derived from five tabs; [ROADMAP](../../ROADMAP.md) proposes measurement, not a current percentage or course grading definition.

<a id="s04"></a>
## 4. Application map and navigation

```text
Signed out: Login / Register
Signed in:
  Discover: dish detail -> Planner / dish-referenced Social composer
  Planner: day/week -> generate -> preview -> save/read/delete own plan
  Social: My posts / Following / Friends / Community; composer; Connections
  Together: Friend -> invite -> accept -> confirmations/photos; streak; memories
  Profile: edit/avatar; Connections; own photos/history; sign out
```

Five tabs answer what food, which plan, which content, whom/current meal state, and my account/content. Memories/Connections are subareas, not extra tabs. Restore shows loading before routing; connection failure offers retry/another account. Signed-out users cannot enter protected tabs. Web >=1000px uses a sidebar; smaller/native layouts use bottom tabs. Selected labels/accessibility states are explicit. No separate public profile route for other users exists.

<a id="s05"></a>
## 5. Accounts and sessions

**Owner B.** Stable server IDs determine ownership/participation/media/plans; display-name changes do not alter identity/history. Auth/session changes affect every feature.

| Field | Rule |
| --- | --- |
| Username |3-30 ASCII letters/digits/dots/underscores; first character letter/digit |
| Normalization | Trim outside whitespace and lowercase |
| Password |10-128 characters; never trim/lowercase |
| Duplicate | Reject without overwriting |
| User ID | Server-generated |

Forms ask username/password only; initial display name is normalized username, editable later. Optional API display_name remains compatible. Registration creates a session and returns profile/expiry. Legacy email users can enter old email as username; physical users.email maps to ORM User.username, preserving data without new email requirements. Credential errors are generic; passwords use Argon2, never plaintext.

Sessions use random server tokens stored hashed. Default8h, configurable1-24h; protected requests use Bearer headers and current expiry/revocation checks. Native SecureStore holds token/expiry, not passwords/photos/profile backups; restart behavior needs device checks. Web is memory-only: refresh requires login. This is not implemented JWT/OAuth/SSO and has no separate refresh flow.

Logout revokes the current session; network failure offers retry rather than claiming success. Expired/rejected tokens sign out. Late restore/logout cannot revive/clear a newer session. Process-local login/register limit defaults 10 attempts/60s per address; shared LAN IPs may share it. This is not distributed production abuse prevention.

Verify registration/profile, duplicate/invalid inputs, honest errors, no secret exposure, revoked-token rejection, and cross-user ownership denial. Forgot/change-password, account deletion, email recovery were not implemented.

<a id="s06"></a>
## 6. Profile and avatar

**Owner B.** Profile shows avatar/fallback, name, username, bio, recent own-post grid and Edit profile/Change avatar/Friends and follows/View my posts/View my meal history/Sign out actions. Name:1-60 nonblank characters; optional bio <=240. Username is displayed without a rename flow. Social shortcut opens more own posts.

Save validates on server and updates Auth state only after success. Avatar processing returns a new version; replacement/deletion cleans old media, database failure cleans unreferenced new media. V2 adds actual crop matching preview with pan/pinch/zoom buttons/rotation/reset. Library avatars remain allowed.

Only owners may read avatar originals; names/initials elsewhere do not grant image access. Broader Friend/partner readership is OPEN. Pink/purple rings are decoration, not Stories/unread. Profile is not a public activity page, verified identity, admin role, or fabricated achievement/follower counter. Private own-grid posts remain private.

<a id="s07"></a>
## 7. Discover

**Owner A.** Dish data includes stable ID/name/description, canteen name/area/description/source/DEMO, integer TWD price, availability, diet, supported tags, source/is_demo, and nullable API nutrition when present. Nutrition fields do not establish verified data for every dish.

| Filter | Behavior |
| --- | --- |
| q | Dish name/description and canteen name; <=100 characters |
| Canteen | Selected canteen only |
| Any / Vegetarian / Vegan | Unrestricted / vegetarian+vegan / vegan entries |
| Category | rice/noodles/soup/light/comfort or none |
| Min/max price | Each entered value1-3000TWD, min <=max |
| Availability | Unavailable dishes excluded |

Filters combine conjunctively; search escapes %/_. Diet is a catalog label, not an allergy/preparation guarantee. Sort by ID ascending, price ascending/descending then ID, or database name ascending then ID. Filter/sort precedes pagination. Default/UI20 per page; API limit 1-100, offset<=100000; total counts all filtered matches.

New filters reset the page. Invalid input must not present old results as accepted new results. Reset restores defaults; category/sort apply quickly while search/prices/diet/canteen follow existing apply behavior. Cards show dish/canteen/price/diet/DEMO. **Photo unavailable** placeholders do not claim real photography. Detail adds description/area/tags/source.

Plan my meals opens Planner without locking this dish; Post about this dish opens Social with validated dish/canteen references. Handle loading, empty catalog/no match, invalid prices, network/retry, missing images, labeled DEMO. Developer tools import catalog data; no app-user admin CRUD exists. Menu maintenance policy is OPEN.

<a id="s08"></a>
## 8. Budget Planner

**Owner A.** Generate catalog combinations, not orders/purchases. Inputs: integer budget_twd1-3000 total; meals1-3 distinct dishes; any/vegetarian/vegan; <=5 supported preferred_tags; optional canteen_id; balanced/budget/nutrition/calories/survival; optional target_kcal100-5000. Two dishes with budget 150 means combined total<=150, not150 each. No arbitrary serving quantities/full weekly menu are implied.

| Mode | Current ranking and caveat |
| --- | --- |
| balanced | Preferred-tag matches then lower price; not certified nutritional balance |
| budget | Lower total price then preference; no travel/promotion model |
| nutrition | Higher total protein then preference/price, not protein/TWD |
| calories | Distance from kcal target then preference/price; completeness/optimality needs review |
| survival | Higher kcal/TWD then price/ID; energy efficiency is not complete diet quality |

Deterministic ID tie-breaks; defined Python algorithms, not learned personalized AI. Algorithm filters available/diet/canteen/budget candidates, rejects >300 with narrowing guidance, builds nonrepeating combinations with dynamic programming by count/cost, ranks retained states, returns <=3 options. One state retained per count/cost does not prove global optimality, especially nonmonotonic calorie targets. Do not promise exactly three/universally best results.

Options contain dishes/canteens, total/remaining TWD, preference matches, potentially missing kcal/macros, mode/explanation. Synthetic150 budget with 60+80 gives140 total/10 remaining, not a bill/savings claim. No match returns options=[]/no_match_reason without silently relaxing diet/budget. Users adjust constraints.

UI: select day -> constraints/mode -> generate -> options/no-match -> preview -> explicitly save. Generate alone does not persist. Only current request results may update UI. Opening hours, live inventory, walking distance, allergies, promotions, arbitrary servings, learned preferences are not enforced.

<a id="s09"></a>
## 9. Nutrition and daily plans

**Owner A.**0006 code exists; provenance/serving/retention/contracts need review. Dashboard reports planned kcal/macros/cost, not intake/exercise/body requirements/medical advice. Goals are UI inputs/defaults, not persistent verified personalized targets.

Goal - Planned Food = Remaining. Macro visualization uses 4kcal/g carbohydrate/protein; 9kcal/g fat; default goal 2000 if absent. These client display calculations do not create source data or recommend2000 universally. Server computes plan totals; not all dashboard calculations are server-only.

Agreed: null means unknown, not0. Known nutrition for two of three dishes needs partial totals/coverage, not a complete daily total. DEMO must remain distinct from verified data. Inspection gap: backend sums known values without adequate per-nutrient coverage; NutritionTotals supports coverage but totals do not consistently use it, and some macro DEMO display cases are incomplete.

Migration 0006 added dish_nutritions. Example seeding only affects dishes present during upgrade. Fresh catalog import afterward can leave no nutrition, and importer accepts no nutrition fields. Do not invent estimates. Source/serving/review date/verification need decisions.

UI: Monday-Sunday strip, today/selected day, previous/next week, Today, schedule markers. Client date uses Asia/Taipei; server receives YYYY-MM-DD. Generate/preview/save, reopen, replace, delete own day plans. One record per user/date, user from auth, with ID/date/budget/mode/slots/stored totals. Breakfast/lunch/dinner/snack are categories, not timed reminders. Save accepts 1-6 IDs versus generate1-3. UI assigns slots by index; no drag/time editor. Friend/Follow never opens private plans.

Server validates dish existence and computes database totals, updates same-day records. Inspection gaps: regex-only dates; duplicate/slot-ID consistency; incomplete save budget/availability/diet enforcement; stored totals with live catalog details rather than immutable snapshots; OPEN retention/history/intake/goal persistence; load failures possibly shown as empty; original CORS method list missing PUT despite PUT save. These are review items, not proof browser save passes everywhere or permission for silent schema/API fixes.

<a id="s10"></a>
## 10. Social and feeds

**Owner B.** Share food-related content with author/time/audience and optional food context. Private album photos never automatically become posts.

Current V2: Question/Meal blog/Poll with 1-1000 nonblank caption/question characters. Questions allow text alone or one camera photo; blogs require one camera photo; new post photos use 4:5. Polls have2-4 distinct options of1-100 characters, one answer per reader, changeable votes, aggregate results after voting without identities. Likes are idempotent set/unset. Flat paginated comments are1-1000 nonblank characters, with own deletion. Editing/replies/moderation/reporting need policy approval. Avatar library selection remains allowed.

Food/canteen/shop references must exist/match. Identity/time come from auth/server. References do not prove purchase/consumption or create a star-rating system. Camera tickets bind user/purpose/session/time; backend validates media. They do not cryptographically prove physical capture. Historical V1 used one library image and optional trimmed caption<=1000; legacy media retains original framing/provenance.

| Audience | API | Readers |
| --- | --- | --- |
| Private | private | Owner |
| Friends | friends | Owner/current accepted Friends, subject to block |
| Community | public | Signed-in BITE accounts, subject to block |

Community is not anonymous Internet or verified NTHU membership. Old posts remain Private unless owners explicitly change them.

| Feed | Content |
| --- | --- |
| My posts / own | Own posts across audiences |
| Following | Community posts by followed authors |
| Friends | Friends/Community posts by accepted Friends |
| Community | Visible Community content after block/access checks |

Follow and Friend may coexist, never substitute. Original default feed is own; do not assume Following. Newest-first/ID-tied pagination originally defaults 20, max50, offset<=100000. Bearer-authenticated image requests enforce current access. Owners change audience/delete, with backend ownership checks and media cleanup; no separate caption-edit/image-replacement endpoint was established by original inspection. V2 interactions/notifications do not imply Stories/DM/external sharing.

Handle empty feeds, incomplete required fields, cancelled capture, invalid/oversized images, honest upload/mutation failures, stale image paths, revoked access.404 may conceal private/unavailable resources. V1 image-required behavior is not a requirement for current text-only Questions/Polls.

<a id="s11"></a>
## 11. Friend, Follow, and Block

**Owner B; C consumes social.interface.** Follow is one-way content interest. Friend requires recipient acceptance and enables Friends posts/Together/participant-gated albums. Block restricts connections/content/new actions. Mutual Follow is not Friend; Friend does not auto-Follow. Neither grants private-plan or unrelated-album access.

Friend codes are server-generated20-character hex strings. Local QR contains the code, not tokens/email/invented deployment URLs, with no external QR service. Rotation invalidates old codes for new requests, preserving friendships. Display/input exist; physical camera scanning/deep links remain unverified.

Lifecycle: unrelated -> code request -> pending Sent/Received -> recipient accepts -> Friend. Sender cancels, recipient rejects, either unfriends. Block removes friendship/both follows. Only recipient accepts; reversed requests do not imply acceptance. No self-friending or substitution with two follows. Cancel/reject/unfriend may share a relation-deletion endpoint.

Connections lists Friends/Received/Sent/Following/Followers/Blocked with pagination/refresh and caller-relative states. No public directory or private-information friend search is implied.

Unfriend revokes Friends-post access, continued invite/accept/confirm rights, and album access, retaining participant history/streak. Follow/Community posts do not independently disappear solely due to unfriend. Reconnect restores only original participants' albums. Block atomically removes friendship/both follows, hides both parties' posts from each other, and prevents new requests/actions. Unblock removes only the caller's block, restores no relationship, and does not negate an opposite block. History/cancellation follow existing lifecycle rules; albums require current Friend. Explain loss of access honestly, not as missing data.

<a id="s12"></a>
## 12. BITE Together

**Owner C.** A session records an invitation between exactly two accounts with server time/lifecycle/verification/credit/recovery. It is not group chat, a purchase, or absolute proof of eating. V2 canteen/shop context does not establish actual dishes/spend/intake or a full saved-plan link.

Current flow: accepted Friends -> mandatory configured canteen -> invitation -> invitee acceptance -> mutual venue GPS (or labeled approved dorm confirmation) -> one fresh square camera photo per participant -> atomic completion/eligible credit/notifications. First valid confirmation permanently locks canteen changes. Before lock only counterpart accepts a versioned proposal. Each participant optionally chooses their own shop once after lock, including after completion; same-choice retries are idempotent without new credit.

| Lifecycle | Meaning/actions |
| --- | --- |
| invited | Waiting for invitee; participant may cancel |
| accepted | Waiting for confirmations/photos; participant may cancel |
| completed | Read history/media under current access; no cancel |
| cancelled | No further confirmation/completion |

At most one invited/accepted session per unordered pair. No automatic whole-session expiry is implied. Valid retries never double-credit. V1 pending sessions require cancel/reinvite; completed history remains.

GPS: finite latitude[-90, 90], longitude[-180, 180], accuracy0-50m, pair distance<=100m, readings<=120s by server receipt. V2 also checks each person inside the snapshotted canteen geofence.100m building defaults need field calibration and do not verify stalls. Two people together outside the venue fail. Client timestamps/GPS do not definitively prove physical presence.

Historical V1 allowed explicitly labeled manual confirmation; any manual participant made completion manual and could still qualify for credit. **V2 has no manual fallback.** Denied/weak/stale/outside GPS stays pending with retry/cancel. Approved TOGETHER_GPS_ENABLED=false snapshots confirmation_mode=test, requests no location, still needs two button confirmations/two camera photos, keeps local streak limits/test labels/provenance forever. Restoring GPS cannot promote tests; pending test sessions need cancel/reinvite. Core defaults true, development env example opts into false.

Raw GPS receipts live transiently in process memory, not SQLite/payload/business logs. Historical cleanup:120s validity; 15s sweep, idle retention up to about 135s; completion/cancel/shutdown clears relevant receipts; restart requires new readings. This is a single local backend, not distributed verification.

V2 native/web foreground adapters exist; device permissions/accuracy acceptance remains separate. Together/notification foreground polling is about 15s, not WebSocket/OS push. Lists are participant-only/paginated. Inviter cannot accept for invitee; one confirmation/photo is insufficient; concurrent confirm/upload/cancel cannot double-credit. Unfriend/block prevents acceptance/confirmation while participant cancellation/history follows lifecycle. Completed history and album access have different permissions.

<a id="s13"></a>
## 13. Shared Memories

**Owner C.** Session photos are private to the two participants under current friendship checks, not shared with all Friends or automatically published to Social.

Historical V1: after completion, select/preview a library image, optional caption<=1000, then authorized upload. Contributions store session_id, authenticated owner_id, contributor_name, caption, server created_at, authorized image_path; multiple contributions form an album. V2 uses one fresh completion photo per participant. Historical albums are read-only; preserve old records without fake GPS/photo provenance.

List/image reads require both participation and current accepted friendship; historical add additionally required completion. IDs/paths, Follow, or a mutual third Friend never bypass access. Unfriend/block retains records/files/history but revokes album access; reconnect may restore original participants' access. This does not settle account deletion, partner-photo removal, or retention.

Edit/delete policy remains OPEN. No auto-download/widget/push-photo/external sharing or automatic partner export consent is implied. Never put private media in a public static directory.

<a id="s14"></a>
## 14. Streak and Recovery

**Owner C.** Streak counts credited events per unordered pair, not consecutive days, all completed sessions, or proven meals eaten. Users may have multiple pair streaks. Identity/count/completion/credit times are server-owned.

| Rule | Value |
| --- | --- |
| Base | Valid completed session under current policy |
| Increase |+1 per qualifying event |
| Daily cap |3 credits/pair/Asia-Taipei day |
| Spacing |>=3h since last credit |
| Continuity |Active through 72h since last credit |
| Idempotency |At most one credit event/session |
| Calendar |Server time, Taiwan day/month |

Uncredited completion keeps history/photos, does not move the72h deadline or consume recovery. Cap is per pair, not invitation direction. Synthetic example:08:00 credit1;10:00 no credit (spacing);11:00 credit2;14:00 credit3;18:00 no credit (cap), assuming all other conditions. New day does not reset spacing.

| Elapsed since last credit | State |
| --- | --- |
|<=72h |active |
|>72h and <=120h |recoverable |
|>120h or none |expired |

Exactly72h stays active;120h stays recoverable. Displayed inactive count may be0 while stored count remains; history is not deleted.

Recovery:2 successful uses/month/pair;48h after 72h lapse. One tap records intent, not immediate credit. A valid completed/credit-eligible Together event is required. Only success consumes quota and increments previous stored count. Month uses server completion in Asia/Taipei. Missing intent/quota/window starts the next eligible streak at1.

Example: noon day 1/count 5 -> noon day 4 exactly72h/active -> afterward through noon day 6 recoverable. Eligible completion with quota yields6/one use. Tapping without completing consumes nothing.

Completion/event/streak share a transaction with SQLite write serialization/session uniqueness. Test concurrent actions, daily cap, exact3/72/120h, day/month rollover, both choosing recovery. Scale-out correctness needs separate review.

<a id="s15"></a>
## 15. Cross-feature journeys

1. **Solo:** sign in -> Discover/filter/detail/source -> Planner/budget -> option/no-match -> preview/save/reopen. Friend/GPS/posting is not required for food utility; daily-save gaps still need acceptance.
2. **Content:** Discover -> dish-referenced composer -> current camera/purpose/audience flow -> Community reader -> Follow -> Following. Follow neither changes audience nor creates Friend.
3. **Shared meal:** code/QR -> explicit Friend acceptance -> invite/canteen/accept -> two confirmations/photos -> completed/credit/history. Legacy email invitation compatibility is not an email requirement for new accounts.
4. **Revocation:** shared album -> unfriend/block -> participant history remains, album denied; third account denied even with path; reconnect can restore original-participant access.
5. **Failures:** network errors must distinguish unsaved from stored data. Current GPS failure stays pending; only explicitly approved labeled dorm mode skips GPS. API-backed actions require the server; local-first is not offline synchronization.

<a id="s16"></a>
## 16. Access matrix

Relations are relative to the resource owner/pair; blocks restrict otherwise permitted access. A historical participant is not automatically a current Friend.

| Resource/action | Owner | Follow-only | Current Friend | Historical participant | Other signed-in | Signed out |
| --- | --- | --- | --- | --- | --- | --- |
| Discover/Planner generation | Yes | Yes | Yes | Yes | Yes | No |
| Own daily plan | Yes | No | No | No | No | No |
| Avatar original | Yes | No | Not automatically | Not automatically | No | No |
| Private post/image | Yes | No | No | No | No | No |
| Friends post/image | Yes | No | If unblocked | Not automatically | No | No |
| Community post/image | Yes | If unblocked | If unblocked | If unblocked | If unblocked | No |
| Post delete/audience | Yes | No | No | No | No | No |
| Invite Together | Current Friend/unblocked pair | No | Pair conditions | History alone insufficient | No | No |
| Accept Together | Invitee + current Friend | No | Not outside session | Invitee + current Friend | No | No |
| Together/streak history | Participant | No | Not outside pair | Yes | No | No |
| Cancel pending | Participant | No | Not outside session | Lifecycle permits | No | No |
| Confirm/capture | Participant + Friend + current policy | No | Not outside session | Still requires Friend | No | No |
| Album list/image | Participant + current Friend | No | Not outside session | Still requires Friend | No | No |
| Historical add Memory | Above + completed in V1; V2 uses completion photos | No | No | Same conditions | No | No |

No administrator bypass exists. A test account has ordinary ownership/participant permissions, not arbitrary album/token/plan access.

<a id="s17"></a>
## 17. Architecture and data

```mermaid
flowchart TD
    U[User] --> E[Expo client: five tabs]
    E --> C[Typed API client and session]
    C --> F[FastAPI REST API]
    F --> A[Auth: accounts/profile/avatar]
    F --> D[Food: catalog/planner/day plans]
    F --> S[Social: posts/relationships]
    F --> T[Together: sessions/photos/streak]
    F --> N[In-app notifications]
    A --> DB[(SQLite)]
    D --> DB
    S --> DB
    T --> DB
    N --> DB
    A --> M[Private media]
    S --> M
    T --> M
```

One modular monolith and logically owned tables, not a microservice/database/deployment per teammate. Each developer has their own local database. Layers: screens/routes for interaction; API/types for requests/auth/timeout/cancellation; auth provider for restore/expiry/revocation; router/schemas for validation/contracts; policies for algorithms/lifecycle/permissions; models/repositories for queries/transactions; core for configuration/media/security/rate/body limits/errors; migrations for ordered compatible schema.

Actual backend uses FastAPI/SQLAlchemy/Alembic/Pydantic/Argon2/Pillow/qrcode with pytest/Ruff/unittest. Client uses Expo Router/React Native/TypeScript/SecureStore/Image Picker/vector icons/local components, plus V2 camera/location/manipulator/gesture/Reanimated. Node/Playwright provide checks. TanStack Query/Zustand/React Hook Form/Zod/WebSocket recommendations are not evidence of installed usage. Reanimated presence does not prove every screen animates.

| Tables/group | Logical owner and role |
| --- | --- |
| users/auth_sessions/avatars | B: identity/legacy username mapping, profile/password hash, token hash/expiry, private avatar versions |
| canteens/dishes | A: source/DEMO catalog, prices/diet/tags/availability |
| dish_nutritions/daily_plans | A: linked nutrition and private user/date slots/stored totals |
| posts/friend_codes/friendships/follows/blocks | B: content/audiences and reciprocal/directional connections |
| together_sessions/streaks/streak_events/memories | C: pair lifecycle, credit/recovery, photo history |
| V2 additions | Venue locations/shops, purposes/likes/comments/polls/votes, policy/venue/mode snapshots, proposals/participant photos/shops, capture tickets, notifications/read state |

Nutrition columns in an existing row are nonnull in model/DDL; nullable API nutrients commonly mean no nutrition row. This is not complete per-field provenance/missing support. Raw GPS has no persistent coordinate table.

Relations: canteen has dishes/shops; dish may have nutrition; users own posts/plans/sessions/avatar; Friend is pairwise, Follow/Block directed; session has two participants, historical contributions and <=one credit event; pair has one streak and many sessions/events. Original sessions had no dish/canteen/plan link; V2 adds venue/shop but not inferred spending or full plan linkage.

Original migration chain:0001 foundation ->0002 Social/Together ->0003 mutual confirmation ->0004 avatar ->0005 connections ->0006 nutrition/day plans. Current0007 adds V2. Startup/health require current revision, never silently downgrade/reset. Keep one Alembic history, preserve applied data, rehearse upgrades on copies/synthetic data, coordinate impact.

Local-first means local backend/SQLite/media, with optional trusted LAN access after host/IP/CORS/firewall setup. Phone uses server LAN IP, not laptop localhost. Launcher defaults loopback. No phone-local offline mutation queue, synchronization/conflict resolution, cloud backup, or always-online server is implied; API actions fail when server is off.

<a id="s18"></a>
## 18. API and errors

Prefix `/api/v1`. Actual FastAPI/Pydantic behavior, [API](../../API.md), [SCHEMA](../../SCHEMA.md), and [OpenAPI](../../openapi.json) must be reviewed together. This overview does not authorize new endpoints or contract changes. The following preserves the original baseline's41 operations for historical orientation; **V2 adds endpoints, so this is not the current exhaustive API inventory**. Use generated OpenAPI at the commit being reviewed. Resource operations require auth except public health/login/register as implemented.

| Method | Path after prefix | Purpose |
| --- | --- | --- |
| GET | /health | Health/schema |
| POST | /auth/register | Account/session |
| POST | /auth/login | Login |
| POST | /auth/logout | Revoke current session |
| GET | /auth/me | Own profile |
| PATCH | /auth/me | Edit name/bio |
| POST | /auth/me/avatar | Upload/replace own avatar |
| DELETE | /auth/me/avatar | Remove own avatar |
| GET | /auth/avatars/{version}/image | Authorized own avatar |
| GET | /food/canteens | Canteens |
| GET | /food/dishes | Search/filter/sort/page |
| POST | /food/planner | Generate options |
| GET | /food/plans/daily | Own date plan |
| PUT | /food/plans/daily | Save/replace own date plan |
| DELETE | /food/plans/daily | Delete own date plan |
| GET | /food/plans/schedule | Own schedule summary |
| GET | /social/posts | Scoped feed |
| POST | /social/posts | Create post |
| PATCH | /social/posts/{identifier}/audience | Owner changes audience |
| GET | /social/posts/{identifier}/image | Audience/block-authorized image |
| DELETE | /social/posts/{identifier} | Owner deletes |
| GET | /social/friend-code | Own code |
| POST | /social/friend-code/rotate | Rotate own code |
| GET | /social/friend-code/image | Code QR |
| GET | /social/connections | Grouped connections |
| POST | /social/friends | Request by code |
| POST | /social/friends/{identifier}/accept | Recipient accepts |
| DELETE | /social/friends/{identifier} | Cancel/reject/unfriend |
| POST | /social/follows/{identifier} | Follow |
| DELETE | /social/follows/{identifier} | Unfollow |
| POST | /social/blocks/{identifier} | Block/revoke relations |
| DELETE | /social/blocks/{identifier} | Remove caller's block |
| GET | /together/sessions | Participant history |
| POST | /together/sessions | Invite |
| POST | /together/sessions/{identifier}/accept | Invitee accepts |
| POST | /together/sessions/{identifier}/cancel | Participant cancels pending |
| POST | /together/sessions/{identifier}/confirm | Confirmation/recovery intent under current policy |
| GET | /together/streaks | Own pair streaks |
| GET | /together/sessions/{identifier}/memories | Authorized album |
| POST | /together/sessions/{identifier}/memories | Historical V1 contribution; not a V2 photo bypass |
| GET | /together/memories/{identifier}/image | Currently authorized album image |

The original inventory omitted likes/comments/notifications now present in V2. It never established admin/payment/ordering/DM/reset-password/memory-edit/delete APIs.41 operations do not equal41 independent features.

Planner runtime input is `target_kcal`; older `target_calories` examples/transport stubs do not establish an accepted alias. Daily save uses plan_date/budget_twd/dish_ids/mode/meal_slots; server derives totals. Many mutation schemas forbid extras; client IDs/prices/timestamps never become authority. Date/range validation gaps still need review.

| HTTP | Situation | User recovery |
| --- | --- | --- |
|401 | Missing/expired/revoked token | Sign in; do not disguise as empty data |
|403 | Authenticated but unauthorized action | Explain action is unavailable |
|404 | Missing or caller-inaccessible resource | Generic unavailable content/session/user |
|409 | Lifecycle/active invitation/stale or distant confirmation conflict | Refresh/retry appropriate step |
|413 | Oversized request | Smaller data/image |
|422 | Invalid fields/references/image | Field-specific correction |
|429 | Auth rate limit | Wait/retry |
|503 | Such as busy transient receipt storage | Retry; historical V1 manual was optional, current V2 has no bypass |
|Network/timeout/5xx | No certain successful result | Honest error/state/retry |

Error envelope includes code/message and optional fields. Never reflect password-bearing input, raw HTML, or internal stack traces as product messages. Old requests/account responses must not overwrite new state.

<a id="s19"></a>
## 19. Security and privacy

Server owns identity, ownership, audiences, friendship, timestamps, catalog prices, completion, credit. Client validation/hidden controls do not replace backend checks. Argon2 password hashes and hashed random tokens stay out of URLs/docs/screenshots/commits/shared accounts. Environment/database/credential files are private ignored local artifacts. No test-admin bypass exists.

| Image stage | Backend behavior |
| --- | --- |
| Receive | Base64 in JSON |
| Byte limit |2,000,000 decoded bytes |
| Format | JPEG/PNG decoded/validated by Pillow |
| Pixel limit |16,000,000 pixels |
| Normalize | Orientation, RGB, resize <=1600x1600 |
| Store | JPEG with random generated filename |
| Metadata | Original EXIF/GPS stripped |
| Read | Authenticated authorized endpoint, not public static upload |

POST/PATCH/PUT body limit is approximately 3,000,000 bytes before parsing.2MB is decimal code limit, not a promise all2MiB images pass. Client compression never replaces server checks.

Access is checked on each read and changes with audience/unfriend/block. Retained records do not guarantee retained access; known URLs are not permanent permissions. Previously authorized viewers may have external screenshots/copies beyond app control.

No background tracking. GPS is foreground/transient, not public precise maps/posts/media metadata or identity proof. HTTP LAN is not HTTPS; use synthetic data on a controlled demo network. Public release needs separate work on moderation/reporting/abuse/account-data deletion/hosting/privacy. Writing a description does not authorize deployment, organization contact, analytics, or real-user collection.

<a id="s20"></a>
## 20. Design, interaction, and accessibility

Instagram-inspired white backgrounds, black text/icons, gray separators, prominent photos, circular avatars, compact controls, sparse pink/purple branding. **No green UI tokens/status** under current decision; user photos retain original color.

| Role | Token |
| --- | --- |
| Background/surface |#FFFFFF |
| Text/primary |#000000 |
| Muted |#666666 |
| Neutral surface |#F5F5F5 |
| Border |#DBDBDB |
| Link/focus |#0064E0 |
| Brand |#C13584 / #833AB4 |
| Error/surface |#B42335 / #FFF0F3 |

Existing macro chart uses blue/red/amber categories, not permission for independent tab themes. ShopeeFood/MyFitnessPal/Locket/Strava are functional references, not integrations/partnerships/claims of feature parity.

Discover: tiles/search/chips/filter/sort/price. Planner: day/week/totals/generate/preview. Social: feed/author/content/audience/real actions. Together: partner/streak/lifecycle/two-photo timeline. Memories: grid/detail/contributor. Profile: avatar/name/bio/edit/connections/own grid/history.

Press/selected/disabled/busy states provide honest feedback; loading/empty/errors/retry stay distinct. Never show success for unsaved actions. Destructive relationship/content actions explain consequences. Aim for touch targets, readable inputs, accessible icon labels, focus/selection/safe areas, non-color-only state cues. Contrast/text-scaling goals require verification, not assumed universal accessibility.

Check narrow/wide screens, long text, network failures, keyboard, varied image ratios, reduced motion. Animations should not block input. All maintained docs and interface text, including accessibility/errors/server explanations, use **English** per15 October 2026 instruction. User content/verified names are preserved. This does not implement localization infrastructure or a language switch.

<a id="s21"></a>
## 21. Quality and verification

Historical evidence from [TEAM-PUBLISH-001](../../handoffs/TEAM-PUBLISH-001.md),14 October 2026:

| Check | Recorded outcome |
| --- | --- |
| Backend pytest |141 passed, one Starlette warning |
| Client Node |42 passed |
| Script unittest |30 passed; 1 skipped |
| Ruff/typecheck/lint |Passed |
| Web export --clear |Passed |
| Real HTTP startup smoke |Passed with disposable synthetic database |

The original description task did not rerun runtime checks. These do not establish every browser journey or native acceptance. Later V2/publication evidence is in [TEAM-PUBLISH-002](../../handoffs/TEAM-PUBLISH-002.md); translation checks are in the English task handoff.

Still separate gates: full E2E on identified snapshot, iOS/Android hardware, SecureStore/avatar/restart, physical GPS/camera/QR, LAN/multiple clients, fresh-machine installation, public security audit, real menu/nutrition/images/licenses/retention/moderation, production scaling, and optimizer global correctness.

| Feature | Verify success and failures |
| --- | --- |
| Auth |Register/login/logout/restore; duplicate/expiry/revoke/network/stale responses |
| Profile |Save/replace/remove/read own; outsider/invalid/oversized/storage failures |
| Discover |Combined filters/sort/page; min>max/special chars/empty/ties |
| Planner |Budget/diet; no-match/missing nutrition/>300 candidates/optimizer review |
| Daily plans |Own save/replace/read/delete; date/duplicates/slots/CORS/snapshots |
| Social |Audience/feed/ownership/interactions; outsiders/block/stale images |
| Connections |Explicit acceptance/independent Follow; self/reverse requests/unfriend/block |
| Together |Two confirmations/two photos; partial/stale/outside/duplicates/cancel/ticket reuse |
| Memories |Correct participants/current Friend; outsider/revocation/history rules |
| Streak |Credit/quota/continuity;3h/daily/72h/120h/month/concurrency |

Definition of Done: evidenced acceptance, actually run appropriate tests, relevant manual UI, updated approved contracts/migrations, handoff, another human's review, then integrated smoke after merge. Existing code/push/AI claims do not replace these. Do not invent performance or availability promises.

<a id="s22"></a>
## 22. Three-person development

| Role | End-to-end scope | Dependencies |
| --- | --- | --- |
| A |Food/catalog/Planner/nutrition/day plans/Python/UI/tests |Auth/shared API/types/Social references |
| B |Accounts/Profile/avatar/Social/Connections/UI/API/tests |Shared security/media and permissions consumed by C |
| C |Together/Memories/Streak/GPS/recovery/UI/API/tests |Auth identity and Social Friend/Block |

A/B/C are roles; do not invent names/handles. Leader is one of three; balance B's foundational workload. Each teammate clones the whole repo, uses separate env/database/media, and short task branches against stable contracts. Do not split into three apps or manually exchange folders near deadline.

Coordinate shared API/types/UI/tokens/layout/core/migrations/contracts. Use module interfaces, not cross-feature internal routers/tables or duplicate auth/transport/primitives. AI reads AGENTS/task/ownership/decisions/code and states files/security/tests first; prompts specify acceptance/allowed/shared/approved/out-of-scope. AI never independently resolves OPEN policy, merges main, force pushes, deletes data, or edits others' code to make tests pass. Humans understand/review diffs.

Scope gate is ownership assistance, not sandbox/approval. CI/branch protection/CODEOWNERS need actual setup; do not claim installed enforcement. Existing screens/components/API remain centralized; proposed src/features extraction needs separate approval. See [FEATURE_OWNERSHIP](../../FEATURE_OWNERSHIP.md).

Shared snapshot: team/development-baseline; not an accepted release or automatic main integration. Use [GETTING_STARTED](../../GETTING_STARTED.md) and [Social Antigravity quickstart](../../ANTIGRAVITY_SOCIAL_QUICKSTART.md). Per-task handoffs and at least twice-weekly integration smoke avoid last-minute incompatibility.

<a id="s23"></a>
## 23. Roadmap to final

|2026 milestone | Goal/evidence |
| --- | --- |
|31 October Proposal |Target50% Core MVP with acceptance evidence, owner/scope/architecture/data strategy, demo slice |
|24 November first pitch |Integrated multi-account build, error/privacy cases, identified commit |
|25 November-6 December |At most 1-2 approved small differentiators after feedback |
|13 December |Proposed feature/large-contract freeze |
|14-26 December |Candidate/polish/device/LAN/rehearsal/logs/limitations/backups/video |
|27 December final |Accepted fixed candidate and assigned demo roles |

Final was explicitly corrected to27 December, not27 November. Product progress and >=50% Python are separate; confirm grading definition with TA rather than file counts. Freeze/weights are management proposals, not automatically lecturer/leader-approved details. See [ROADMAP](../../ROADMAP.md).

<a id="s24"></a>
## 24. Future features and exclusions

Likes/comments were future proposals in the original inspection; V2 now implements them under its explicit contract. Other candidates remain unapproved: Food Passport/achievements, XP/levels, monthly/semester recap, deeper dish/plan-to-Together integration. Each needs event definitions, anti-farming/value, consent/preview, reviewed contracts/data. Friend/Follow are now core, not merely future ideas.

Experimental directions: Food Quests/Wrapped/Pet, group check-in, real-time/OS push, Locket-style widgets/photo delivery. In-app foreground notifications now exist; they are distinct from reliable closed-app delivery on an intermittently available local server.

Recaps must distinguish completed sessions from credits, planned cost from actual spend, planned nutrition from intake. Favorite canteen needs appropriate session data and metric definitions; current venue context alone does not prove eating there. Partner-photo exports need consent/preview, never automatic external posting.

AI Food Lens remains explicitly excluded. Payments/delivery, managed auth, paid cloud hosting, anonymous Community, background tracking, public release require new scope decisions/impact review. Do not promise every idea by final.

<a id="s25"></a>
## 25. OPEN decisions and identified gaps

Inspection observations are not necessarily reproduced browser/device bugs. Reporting them does not authorize a fix or settle contracts.

| Decision | Required coordination |
| --- | --- |
|Real food sources/update ownership/prices |A + leader |
|Dish imagery/license/provenance/media ownership |A + shared |
|Nutrition source/serving/review/missing/partial/DEMO |A + leader |
|Daily retention/history/snapshots/replace/delete |A + shared |
|Persistent goals/intake tracking/data meaning |A + leader |
|Broader avatar readership |B + C + leader |
|Shared memory edit/delete/partner records |C + B + leader |
|Moderation/reporting/abuse/rollout |B + leader |
|Account/data deletion and shared history |Shared + owners |
|Final extensions |Team |
|Python grading definition |Team + TA |

Original inspection gaps retained for review:

- Old docs referenced0004/0005 or no daily plans while source had0006; current V2 is0007. Older manual/album/native-GPS assumptions are superseded by the current contract.
- API/schema daily-plan fields/types differ in places from runtime Pydantic/DDL; reconcile rather than using examples as authority.
- target_calories examples do not replace target_kcal. Nutrition mode maximizes total protein, not protein/TWD.
- One DP state per count/cost needs global-optimality review, especially calories.
- Known-value sums lack complete coverage/provenance; fresh post-migration catalog import may have no nutrition.
- Regex dates, duplicates/slots/budget/availability, schedule range not enforcing a historical31-day claim, stored totals with live dish data need acceptance work.
- Original CORS PUT omission and daily-load error-as-empty branches need review at current source; do not claim cross-origin browser acceptance from old tests.
- Native GPS adapter was missing in original V1; now implemented but physical testing remains. QR display is not accepted native scanning.
- Original Together lacked venue/dish/plan links; V2 adds canteen/shop, not complete planned-meal linkage or actual spend.
- Avatar remains own-only and public profiles absent. Newer Friends/Community/current-Friend album decisions supersede older own-only/participant-only descriptions.

Proposed priority: resolve blocking policy/contracts; small owner-reviewed fixes for core/browser/data correctness; verify one snapshot on selected browser/native/LAN; source real data/images or retain honest DEMO; then select extensions/polish. Do not silently bundle all fixes into a description or file-move PR.

<a id="s26"></a>
## 26. Demo and introduction copy

Prepare a server, labeled synthetic catalog, accounts A/B, outsider C, and nonprivate demo imagery. Rehearse on the actual candidate with backups/video; a script is not a passing demo.

1. Explain budget/food-choice/invitation problem.
2. A signs in; show profile and DEMO labels.
3. Discover search/filter/sort/detail/source and no-match.
4. Planner budget/two dishes/total/remaining and lower-budget no-match. Show honest nutrition/missing labels.
5. Daily preview/save/reopen/delete only after its browser gate passes; disclose limitations otherwise.
6. A posts Private; C denied; A explicitly changes Community and C can read.
7. Follow does not unlock Friends; request and accept Friend.
8. Invite/accept Together at a canteen; one confirmation/photo is insufficient; complete current V2 two-confirmation/two-camera-photo flow. Explain GPS or approved dorm label and credit state.
9. A/B media visible under permission, C denied even with path.
10. Unfriend/block revokes album while preserving participant history.
11. Explain streak/recovery with policy/tests or clearly labeled synthetic fixtures; changing a device clock is not server-time evidence.
12. State completed work, limitations, next milestone.

### Short Proposal introduction

> NTHU BITE helps students discover food, plan within a budget, and connect through shared meals. Discover and the Python Planner narrow catalog choices; Social supports audience-controlled questions, meal blogs, and polls. Together requires both participants' confirmation and two fresh photos under its current policy. Private memories and pair streaks preserve shared history. The local MVP uses Expo/React Native, Python FastAPI, SQLite, and private media; DEMO data and unresolved data/privacy decisions are clearly labeled.

### Introduction for a new teammate

Five tabs are owned as three full-stack areas: Food, Accounts/Social, Together. Solo utility starts with catalog/budget algorithms. Follow serves Community content; Friend requires explicit acceptance and enables Together. Server-controlled lifecycle and eligible credit enforce spacing/daily/continuity limits; albums require current friendship and participation. Plans, confirmations, and actual purchases/intake are different. No ordering/payment or inferred consumption exists. Code must be accompanied by test evidence/limitations. Separate clones/branches, stable interfaces, human reviews, and frequent integration matter more than turning every vision idea into a final-delivery promise.

<a id="s27"></a>
## 27. Glossary and references

| Term | Meaning |
| --- | --- |
|Catalog/canteen |Imported food/location metadata, not automatically verified |
|Diet |Catalog classification, not allergy guarantee |
|Candidate/daily plan |Generated preview versus private persisted user/date plan |
|Planned nutrition |Estimate from plan data, not consumed intake |
|Audience/feed |Reading policy versus queried own/following/friends/community scope |
|Community/public |Signed-in accounts, not anonymous Internet |
|Friend/Follow |Explicit accepted relation versus one-way content interest |
|Participant |Inviter/invitee in a two-account session |
|Completed/credited |Current completion requirements met versus a qualifying streak event |
|Recovery |Restore stored continuity through valid credit within quota/window |
|Memory/private media |Session photo contribution read through current authorization |
|Local-first |Local server/storage, not offline sync |
|OPEN |Unresolved owner decision |
|Baseline |Review/integration snapshot, not automatically a release |

| Topic | Sources |
| --- | --- |
|Decisions/scope |[DECISIONS](../../../DECISIONS.md), [PRODUCT_SCOPE](../../../PRODUCT_SCOPE.md) |
|Architecture/technology |[ARCHITECTURE](../../../ARCHITECTURE.md), [TECH_STACK](../../../TECH_STACK.md) |
|Design |[DESIGN_SYSTEM](../../../DESIGN_SYSTEM.md), [tokens](../../../apps/client/src/components/tokens.ts) |
|Auth |[schemas](../../../backend/app/modules/auth/schemas.py), [router](../../../backend/app/modules/auth/router.py), [security](../../../backend/app/core/security.py) |
|Food |[schemas](../../../backend/app/modules/food/schemas.py), [repository](../../../backend/app/modules/food/repository.py), [planner](../../../backend/app/modules/food/planner.py), [router](../../../backend/app/modules/food/router.py) |
|Nutrition |[models](../../../backend/app/modules/food/models.py), [0006](../../../backend/migrations/versions/v0006_meal_planner_schedule.py), [NutritionSummary](../../../apps/client/src/components/NutritionSummary.tsx) |
|Social |[schemas](../../../backend/app/modules/social/schemas.py), [router](../../../backend/app/modules/social/router.py), [connections](../../../backend/app/modules/social/connections.py), [interface](../../../backend/app/modules/social/interface.py) |
|Together |[schemas](../../../backend/app/modules/together/schemas.py), [router](../../../backend/app/modules/together/router.py), [policy](../../../backend/app/modules/together/policy.py), [locations](../../../backend/app/modules/together/locations.py) |
|Media |[core/media.py](../../../backend/app/core/media.py) |
|Contracts/data |[API](../../API.md), [SCHEMA](../../SCHEMA.md), [OpenAPI](../../openapi.json), [DATA](../../DATA.md), [DEMO](../../data/demo-catalog.json) |
|Teamwork |[TEAM_WORKFLOW](../../../TEAM_WORKFLOW.md), [FEATURE_OWNERSHIP](../../FEATURE_OWNERSHIP.md), [ownership.json](../../ownership.json) |
|Setup/deadlines |[GETTING_STARTED](../../GETTING_STARTED.md), [RUNNING](../../RUNNING.md), [ROADMAP](../../ROADMAP.md) |
|Evidence |[TEAM-PUBLISH-001](../../handoffs/TEAM-PUBLISH-001.md), [TEAM-PUBLISH-002](../../handoffs/TEAM-PUBLISH-002.md), [APP-DESCRIPTION](../../handoffs/APP-DESCRIPTION.md) |
|Current V2 |[Contract](../../features/SHARED-SOCIAL-TOGETHER-V2.md), [handoff](../../handoffs/SHARED-SOCIAL-TOGETHER-V2.md) |

When behavior/policy changes, owners update affected descriptions with the same reviewed PR, date/baseline, and implementation-versus-acceptance distinction. Editing prose never changes API/DDL authority. Surface conflicts rather than choosing convenient claims. Never add passwords/tokens/raw GPS/private image paths/real users when synthetic examples suffice.
