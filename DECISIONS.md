# Decision Register

## Bibi best-match ranking — 2026-11-14

Direct leader decision in a Claude Code conversation (no GitHub Issue); details in
`docs/agent-prompts/BRIEF-BIBI-RANK.md`:
- `POST /food/bibi` accepts prompts up to **1000** chars. `BibiIntent` gains `min_price_twd`,
  `cuisine`, `prefer`, `avoid`, `novelty`, and `order` gains `best_match` as the default.
  `BibiResponse` gains `reasons` (server-checked facts per dish, never advice or flavor claims).
- Add-ons, drinks and desserts (catalog `Category:`) are left out unless the prompt asks for them.
- Preferences, avoided words, cuisine and novelty only **rank**; they never filter and never
  count as verification. Spice/texture stay "unverified" warnings. Allergens and invalid numbers
  still return no dishes; providers still cannot weaken diet/budget/protein.
- Novelty reads only the caller's own meal logs through the existing taste profile.

## BITE Vision receipt mode through the Antigravity CLI — 2026-11-13

Direct leader decision in a Claude Code conversation (no GitHub Issue):
- BITE Vision offers two modes: **Dish** (existing local ONNX recognizer, unchanged) and
  **Receipt**. Receipt photos go to the server, which runs the local Antigravity CLI (same
  pattern as Bibi) to read store, items, quantities, prices and total as JSON. The server then
  matches each item to catalog dishes by price, English name and vendor; the user confirms.
- The receipt image is re-encoded without metadata into a temporary directory, read once and
  deleted; it is never stored. Printed item names are user content and shown as read.
- **No CP or progression reward** for receipts in this version: picking a dish from a receipt
  is the same as picking it manually. A receipt is not proof of purchase.
- New endpoint `POST /vision/receipt`; 503 when receipt reading is not enabled on the server.

## Bibi through the Antigravity CLI and softer unverifiable constraints — 2026-11-13

Direct leader decision in a Claude Code conversation (no GitHub Issue):
- **Provider.** The Gemini API has no free option for this team, so the server may extract
  Bibi's intent by running the local Antigravity CLI (`agy -p ... --json-schema`, fastest
  Flash model) on the demo laptop. It uses the leader's Antigravity quota, not paid API billing.
  The CLI only returns a `BibiIntent`; dishes still come from the server's catalog query, and
  `constrained_intent` still stops the model from weakening explicit diet/budget/protein.
  `BibiResponse.provider` gains `"agy"`. The leader accepts the latency (measured 9-42 s) and
  that user prompts are sent to Google through that CLI; this is a course project demo.
- **Unverifiable constraints.** Spice, texture, nutrition words, location/opening hours and
  unrecognized parts no longer empty the answer: Bibi searches with the filters it can verify
  and warns that the rest is unchecked. **Allergens still return no dishes**, as do invalid
  numbers and prompts with no verifiable filter at all. Supersedes "Unsupported/invalid hard
  constraints return no dishes" in `docs/API.md` for the soft cases only.

## Two-person team, 12-10 freeze and BITE Vision as the spearhead — 2026-11-12

Direct leader decision in a Claude Code conversation (no GitHub Issue):
- **Team.** One member withdrew from the course, so the team is now two people. Ownership
  in `docs/ownership.json` is unchanged until the leader reassigns the withdrawn member's
  areas in a separate change. Until then, the leader reviews those paths.
- **Roles.** Person 1 keeps the experience stable and polished: real catalog data, the
  demo journey, e2e checks, usability fixes. Person 2 builds the spearhead, BITE Vision.
- **Dates.** The 11-24 first pitch is a progress check, not a freeze. The **feature
  freeze is 2026-12-10** (contracts, API, schema and new features). After it: fixes,
  polish and rehearsal only, until the 12-27 final demonstration.
- **Spearhead.** BITE Vision recognizes a dish from **3-5 reference photos per dish**
  (few-shot prototypes on the existing MobileNetV3 embeddings), so the team can collect data
  from its own meals. A4 and A5 of the BITE Vision approvals stay OPEN.
- **Constraints.** No server, no paid services, few test users. Demos run from a laptop
  on a hotspot LAN. Evidence comes from the team's own daily use of the app and a
  five-person usability test, not from a large pilot.
- **Dropped:** a live 3D table scene over WebSocket. Reconsidering it needs a new decision.

## Web feedback round: boxes, Feed, Table privacy, friends, dating and banner — 2026-11-12

Direct leader decision in a Claude Code conversation (no GitHub Issue). Coordinated
High-impact change across Social, Together and shared code:
- **Friend = mutual follow.** This supersedes "Follow does not become friendship" in
  [Friend, Follow and Social audiences — 2026-10-11](#friend-follow-and-social-audiences--2026-10-11).
  Accepting a friend request makes both people follow each other; a follow-back
  creates the friendship; unfollowing or unfriending ends it, and unfriending also removes
  both follows. **Existing mutual-follow pairs are converted to friends now** (forward-only
  migration). The leader accepts that their Friends-audience posts become visible to each other.
  Block keeps its stronger rules.
- **Table privacy.** A table is Public (listed in Explore) or Private (hidden; joined by
  invitation or by its room code). The host can invite friends. People at the same table can
  follow or add each other from the table.
- **Feed = "Lunch Board".** For you / Friends tabs replace the four scope buttons, and the user's own
  posts move to Profile. A "Right now" strip shows open tables; posts read as receipts and link to their
  next step (plan the dish, join the table). Cursor paging and a "new posts" pill. Audience rules stay.
- **Dating is removed.** The `/match` swipe/meal-date UI is removed; its write endpoints
  return 410 like the old queue; existing data stays as history (no destructive migration).
- **Profile banner is removed.** UI removed; `PUT /club/banner` returns 410; DB columns stay;
  stored banner files are no longer served. This supersedes the 2026-11-08 banner decisions.
- Opened boxes (sheets/panels) must bring the result of an action into view and confirm it;
  the Discover dish box uses the Receipt style.
- **Post photos may come from the device library** (follow-up the same day). This relaxes the
  camera-only rule for Feed posts only. Uploads are labeled "From library", carry no capture ticket,
  and never count as meal proof, photo XP or verified progression. Together meal photos stay camera-only.
- **Chat** (same day): a table's group chat is permanently deleted (messages and Bibi activities) two
  hours after the meal time, when check-in closes, or at once when the table is cancelled. Afterwards
  it answers 410. **Anyone may start a direct chat** with a discoverable person. A non-friend's chat
  is a message request: one message until the recipient accepts, which can be done by replying.
  Declining deletes it and blocks that requester from asking again. Friends chat directly, and blocks
  always win. This supersedes friends-only direct chat.

## Progression system, Night Market theme and Planner redesign — 2026-11-12

Direct leader decision in a Claude Code conversation (no GitHub Issue). Approves
[SHARED-PROGRESSION](docs/features/SHARED-PROGRESSION.md) as the full system:
- XP, Bite Coins, Food Stamps, quests, achievements, rarity and seasons. This includes a new shared module
  `progression`, one migration, and server-side locking of wardrobe items. The existing `cp` becomes an alias of XP.
- **The 11-18 feature freeze is moved** by the leader to fit the full system. Integration
  must stay runnable for the 11-24 pitch.
- **Verified actions only** count toward Epic and Legendary unlocks. Self-reported logs keep the
  3-a-day cap.
- **Visibility is chosen by each user**, with per-field toggles. Calories, spending and meal history
  are never public.
- The **Night Market** theme switches automatically from 18:00 to 05:00 Taipei time, with a Day / Night / Auto setting.
- The Planner screen (Food owner) is redesigned on the front end only, with the same APIs; the Food owner reviews it.

## BITE Vision approvals A1–A3 and three-agent sprint — 2026-11-12

Direct leader decision in a Claude Code conversation (no GitHub Issue). Approves
[SHARED-BITE-VISION](docs/features/SHARED-BITE-VISION.md) section 4:
- **A1:** add `onnxruntime` (with NumPy) to `backend/requirements.txt`.
- **A2:** a separate training environment with CPU `torch`, `torchvision` and `onnx`
  in `ml/requirements-train.txt`; never imported by the app.
- **A3:** new shared module `backend/app/modules/vision/` and `POST /vision/recognize`
  as in spec section 3. Food and Together owners still review at merge.
A4 (commit model files) and A5 (TA confirmation) stay OPEN. Until a trained model
exists, the endpoint must answer an explicit "model not available" error, never a guess.

Work split for 11-12 to 11-17, each on its own local branch and worktree, not pushed:
Codex — Vision backend and `ml/bite_vision/` pipeline; Antigravity — tests only
(Vision contract tests, client tests, full `make test` reports); Claude Code — leader,
coordination, design and front-end (Brutal UI phase 3 on shared screens).

## Profile banner upload limit 10 MB — 2026-11-08

The leader raises the banner original limit from 5 MB to 10 MB. Only `PUT /club/banner`
gets the larger decoded (10 MB) and request (14 MB) bounds; avatar photos and post
images keep the shared 5 MB / 7 MB policy. Normalized banner output may use up to 10 MB.

## Avatar v2: chibi, body types, layered clothing, outfit codes — 2026-11-08

The leader chooses a chibi art style, two base bodies (male/female), Roblox-like
mechanics with original art (scale sliders, layered tops/bottoms/dresses/outerwear,
accessory attachment points for later, saved outfits), default white short-sleeve tee
plus white shorts, three saved outfits with shareable outfit codes (no height inside),
and seated avatars around the Table lobby. No DB migration; data stays in the existing
JSON column. Contract: [SHARED-AVATAR-V2](docs/features/SHARED-AVATAR-V2.md).

## Personal avatar, NTHU wardrobe and Table lobby — 2026-11-08

The leader assigns Claude Code as lead for Table and Profile, with Codex as the
Python assistant. Approved: replace the RobotExpressive example with a
project-generated customizable avatar (height, body sliders, skin, hair, outfit
colors) including an NTHU collection that may freely use the NTHU name and
Tsinghua purple (course project, not distributed). Table members see each other's
avatars in a 3D table lobby even when a member's profile is private. Exact height
in cm stays owner-only. Dating swipe moves to its own `/match` route. Profile tabs
become Posts · Tables · Locker · Only you. No commit snapshot is required first.
Contract: [SHARED-AVATAR-LOBBY](docs/features/SHARED-AVATAR-LOBBY.md).

## Full-page Profile and uploaded banner — 2026-11-08

The leader explicitly replaces the boxed green Profile with a page that starts
at the top, uses the app background and a larger avatar, and shows actual
following/follower/received-like totals. Wide navigation moves to a left rail;
narrow or zoom-reduced CSS viewports use bottom navigation. Existing routes stay.
A banner fades into the background through the display-name area. This requested
functional fade supersedes the earlier no-gradient rule for this banner.

The leader chooses uploaded photos, GIFs and videos. The coordinated assignment
includes local normalized media, additive schema 0016, protected media/summary
routes, small SDK-compatible gradient/video/filesystem/document-picker adapters
and portable imageio-ffmpeg. No paid/cloud service or remote media URL is used.
Require explicit Save, canonical profile access, revisions and bounded decoding;
strip source audio/metadata and provide static fallback/reduced-motion behavior.
Keep original data and older previews intact; upgrade a fresh private copy.
Affected-owner review remains required before integration; no merge is implied.
Contract: [SHARED-PROFILE-BANNER](docs/features/SHARED-PROFILE-BANNER.md).

## Table and character Profile implementation — 2026-11-08

The direct assignment authorizes the coordinated Table/Profile slice described in
[SHARED-TABLE-PROFILE](docs/features/SHARED-TABLE-PROFILE.md), including additive
query/API fields, schema 0015, client adapters and small Three.js/R3F/Expo GL
rendering dependencies. Keep the selected Club visual system and existing routes.
Table separates Explore, complete My plans and Inbox. Profile centers the example
character, wardrobe and personal identity; journal/activity remain private.

Use the bundled CC0 RobotExpressive model temporarily. No personal 3D modeling,
face reconstruction, cloud avatar service or real NTHU garment asset is created.
Three free sample palettes demonstrate equip/pose persistence; they are explicitly
examples, not earned inventory or actual school uniforms. Wardrobe mutations are
authorized and revision-checked by Python. Other viewers follow profile permissions.
The original database and previous preview remain intact; only a private copy is
upgraded for the running preview. Course grading criteria remain unconfirmed.

## Strict Python majority across the entire project — 2026-11-08

The leader explicitly clarifies that Python must account for **more than50% of
the code across the entire NTHU BITE project**, including client, server and
project tooling within the grading scope. This is a project-wide constraint on
all existing and future features, not a separate ratio for Profile3D/wardrobe.
It is stricter than the earlier >=50% planning floor. No current percentage or
coursework compliance is claimed without measurement.

Keep authentication, catalog/inventory ownership, outfit compatibility/equip
validation, reward rules and business calculations in Python/FastAPI. Use Python
for substantive offline asset tooling where appropriate: Blender automation,
asset validation, batch export and preview generation. Client TypeScript remains
responsible for the interface and interactive rendering. Do not add padding,
duplicate implementations or count vendor/generated files to manufacture a ratio.

Measure before and after implementation using a documented source scope; the
course/TA definition of the grading metric still requires confirmation. Python
asset scripts count toward the requirement only if that definition permits them.
Evaluate every feature against the whole-project ratio. If a selected approach
would violate that ratio under the actual metric, revise its scope or architecture
before implementation rather than claiming compliance.


## Original Club fidelity, production GSAP and cleanup — 2026-11-08

The leader says the implementation does not match the selected Club prototype,
requests preserving that design with less pastel colors, explicitly adds GSAP,
and assigns a repository/docs cleanup plus thoughtful feature coordination.
This direct coordinated assignment authorizes shared visual/navigation appearance,
local fonts, small GSAP dependencies, existing-flow improvements and portable
startup/test fixes. No Issue number was supplied. The former web-prototype-only
GSAP and simplified cobalt visual choices are superseded. Five routes, APIs,
privacy, accounts, original data and active preview are preserved.

Use the original Club composition, richer forest/amber/terracotta, local licensed
fonts, purposeful web GSAP/native fallback and reduced motion. Do not invent
product policies/data or convert attendance into proof. The user subsequently
asks to reduce expensive skill usage: use focused reads and checks, no additional
agents or repeated multi-stage reviews; finish already assigned bounded work.

Cleanup is evidence-based: remove disposable pytest fixtures/cache, repair stale
links and separate canonical setup from dated history. Preserve saved/private
DB/media, active preview, backups/worktrees, skills, migrations, lockfiles and
authored course materials. Record removed paths/bytes and retained categories.
No history rewrite, push, merge or public deployment is authorized.


## Club implementation and anti-slop completion — 2026-11-08

The direct assignment asks to implement the existing plans, refresh UI/UX using
[Vanszs/Anti-AI-UI](https://github.com/Vanszs/Anti-AI-UI), and proceed autonomously
while the leader is away. Continue the existing
[Club contract](docs/features/SHARED-CLUB.md) and
[implementation plan](docs/plans/2026-11-08-club.md); no GitHub Issue
number was provided. This coordinates Food, Social, Together and shared integration.

Club supersedes older Instagram appearance: white/ink, cobalt actions, solid yellow
accents, native system typography, semantic icons, varied content hierarchy and
reduced motion. Five labels are Discover, Planner, Feed, Table and Profile, with
existing route identifiers and dating/history retained. No decorative gradients,
remote font dependency, invented menus/nutrition/counts or automatic photo sharing.

Implement existing Bibi, journal, CP, opt-in rankings/private heatmap and party
contracts. Photo posts contribute 50,000 CP once per Taiwan-local server day;
meal logs contribute 10,000 each up to four per day. Deletion removes derived
credit. Party attendance is self-declared and currently awards no additional CP.
Generic group invitations cannot bypass party capacity; automatic host departure
cancels the table, preserving historical membership/attendance. Cancelled party
member chats remain accessible under the existing conversation policy.

Preserve the mixed working tree and original saved database/media. Synthetic
upgrades and disposable browser/API checks are authorized. No merge, force push,
public deployment or real provider call is part of this implementation. Open
product policies and physical-device acceptance remain explicit follow-ups;
autonomous implementation does not manufacture third-party review or TA approval.

## Together swipe dating and meal dates — 2026-10-29

The user explicitly approves the reviewed Together replacement plan, clarifies
that it is dating through finding a meal companion, requires structured shared-meal
appointments and substantial server-side ranking, and preserves existing data.
This direct coordinated High-impact assignment supersedes automatic queue pairing,
one-active-match slots and the old Together UI for the new dating experience.
See [the contract](docs/features/TOGETHER-SWIPE-MATCHING.md).

Explicit new discovery consent is required even for existing matching profiles.
Only reciprocal Likes create a new dating match/chat; multiple matches are allowed.
Matching-specific photos can be viewed before matching by eligible opted-in users;
private avatars/Social remain governed separately. Unmatch closes the dating chat,
cancels its upcoming dates and prevents rediscovery without removing follows,
creating restrictions, leaving groups or resetting streaks. Hard block remains
stronger. Old queue writes retire with 410; legacy matches/data remain historical,
never converted into mutual-Like consent. Existing RSVP/revision/attendance guards
apply to new meal dates; attendance is self-confirmed, not GPS proof.

The implementation may add a forward-only migration and focused client/server,
API/schema/OpenAPI, health/migration helper and regression changes. Preserve all
unrelated dirty work; do not apply to saved data, reset accounts/media, push, merge
or deploy. Human cross-owner review remains required before integration.

## View another person's Bio page - 2026-10-18

The leader directly requests a Bio/profile page for other users. This authorizes
the authenticated person route and coordinated identity links across Social,
Connections and Together. Reuse the existing Person API and profile authorization;
no new privacy, matching or relationship rules. Show display name, public handle,
permitted avatar/bio and connection state; private/restricted shells remain
minimal, unavailable people use neutral errors. Own identities open the existing
editable Profile. No database migration or new dependency is needed.

## Other people's avatars - 2026-10-18

The leader directly requests fixing other users' avatars being invisible. This
authorizes coordinated Auth/Social/Together API metadata and client rendering
changes, superseding the earlier owner-only avatar reader decision. Mutations
remain owner-only. Signed-in viewers may read public-profile avatars and private
avatars only with an approved active follow. Either direction of hard block or
connection restriction denies access, including a known old avatar URL. Pending
follows/reconnections, shared groups and matching alone do not grant private
avatar access. Explicit matching-card photos retain their separate consent rules.
No database migration or public static media endpoint is needed.

## Local demo accounts and image quality - 2026-10-18

The leader directly authorizes importing the supplied local portraits into
fictional demo accounts, adding public food posts using those accounts and
permitted online food photos, and preparing matching for local testing. This
permits explicit development seeding in this clone, not production fake users,
public deployment or changes to existing users. Demo names/content must be clear;
portraits do not establish the depicted person's identity, age or gender.

The same steering raises image uploads to 5 MB and removes the 16 megapixel
application limit. Apply it consistently to avatars, matching/group photos,
Social and Together media. Retain private media authorization, metadata removal,
format/byte validation and decompression-bomb safeguards. Preserve high-resolution
output within the byte budget; remove fixed 1024/1600 px reductions.

**Legend:** `AGREED` = explicitly agreed in planning conversation; `RECOMMENDED DEFAULT` = technical suggestion in this package, can be changed by Impact-Based Approval; `OPEN` = not yet decided. Do not treat recommendations as user-approved requirements.

## Agreed

| Area | Decision |
|---|---|
| Language | English for all maintained project documentation and app interface text; explicitly requested by the leader on 2026-10-15 for the multilingual team |
| Product | Modular food/social super-app for NTHU; long-term vision separated from MVP |
| Client | React Native + Expo + TypeScript, targeting iOS, Android, Web |
| API | Python FastAPI; REST/OpenAPI primarily, WebSocket where real-time delivers value; REST-first MVP |
| Server | **Modular monolith** (one FastAPI backend, distinct feature modules) |
| Data | Shared database, logically owned tables per module; SQLite for MVP |
| Deployment | **Local-first, cloud-ready**, no paid services for MVP |
| Auth | **Real local authentication** for MVP; previous managed-auth decision superseded for MVP; managed auth remains a future possibility |
| Media | Local image files for MVP; cloud object storage replaceable later |
| Team | Feature Ownership; all 3 do frontend and backend |
| Git | One GitHub **monorepo**; one task branch per Issue; PR reviews before merge |
| Coordination | GitHub Issues + Projects; per-task handoff notes; task-focused AI context |
| Change control | Impact-based approval for shared code/data contracts |
| Quality | Balanced testing: Python unit/API tests, manual UI checks, basic CI, PR review |
| Design | Instagram-inspired white/black interface, gray separators and sparse pink/purple accents; no green. Latest 2026-10-11 refinement supersedes the earlier pastel requirement. |
| Navigation | Five tabs: **Discover, Planner, Social, Together, Profile** |
| Motion | Adaptive: restrained everyday motion, expressive special moments; owner creative freedom within system |
| Scope | Layered Core MVP → High-value Extensions → Experimental |
| Together | V2: venue-bound mutual GPS + two camera photos; no fallback. Temporary explicitly labeled dorm test mode approved 2026-10-15; preserve historical V1 verification. |
| Streak | Per pair; one qualifying meal = +1; max **3 streak points per pair per Taiwan-local day**; >=**3h** between credited events; **72h** continuity threshold |
| Recovery | One-Tap Recovery; **2 uses per month per streak**; **48h** recovery window after 72h lapse; successful recovery requires valid Together check-in; group streaks future |

## Recommended implementation defaults (not yet agreed as binding)

- Python **SQLAlchemy 2.x + Alembic** and Pydantic models; one migrations history.
- Password hashing with **Argon2id** via a maintained library; short-lived access tokens, secure refresh/session design; server-side authorization on every protected operation.
- Expo Router, TanStack Query for server state, Zustand only for small client state; React Hook Form + Zod if needed.
- Expo Image Picker and Expo Image; Reanimated for custom motion where warranted.
- Generate TypeScript API types from FastAPI OpenAPI contract when feasible, with schema verification in CI.
- No WebSocket until a working REST/polling check-in flow is stable.
- Local backend with a stable LAN address for device demos, with a rehearsal and backup demo video.

## Dated approvals and remaining implementation decisions

### English project language and teammate onboarding — 2026-10-15

The leader directly requests an English Antigravity/Social onboarding guide first,
then normalization of all project documentation into English and publication to
GitHub. All maintained documentation and app interface text must use English,
including server-generated explanations, errors, accessibility labels and setup
instructions. This supersedes earlier multilingual-interface suggestions for the
current scope. Preserve user content, verified proper names, source URLs, API
identifiers and historical evidence. Historical non-English user instructions
are rendered as English translations, retaining their date and authorization scope.

This authorizes coordinated documentation/rules and existing UI/backend copy
translations, validation, commit and push to `team/development-baseline`; it does
not change API/schema/auth behavior, authorize a merge to main or public deployment,
or approve new Social features. Direct assignment: SHARED-ENGLISH-DOCS, no invented
GitHub Issue. See [handoff](docs/handoffs/SHARED-ENGLISH-DOCS.md).

### Publish current project and clear local test data — 2026-10-15

The leader directly requests (English translation) “push the project to GitHub
and remove unnecessary caches and the data I used for testing”. This authorizes committing/pushing the current
workspace snapshot to the existing `team/development-baseline` review branch,
removing disposable caches and clearing this clone's local test accounts,
sessions, social/relationship/Together/activity records, private test media and
synthetic DEMO catalog. Back up local data privately first; retain sourced NTHU
venues/shops, environment configuration, dependencies and other worktrees.
Include the current previously approved feature work and documentation. No
merge to main, force push, public app deployment or product-policy change.
See [publication handoff](docs/handoffs/TEAM-PUBLISH-002.md) for actual results.

### Social, notifications and Together V2 — approved implementation, 2026-10-15

The leader explicitly instructs (English translation): “fully implement all the
changes just suggested”. This authorizes the coordinated High-impact Social/Together/Food
API/schema/client/config changes described in
[the implementation contract](docs/features/SHARED-SOCIAL-TOGETHER-V2.md), following
the two prior plans. This is a direct task, with no invented Issue. Preserve
unrelated dirty files and use the current development branch; no merge/push or
public deployment is requested.

Agreed: avatar positioning/crop; camera-only new post/Together photos; blog4:5,
Together1:1; Question/Blog/Poll; likes and own-deletable flat comments; optional
post venue/shop; mandatory Together canteen; counterpart-approved changes only
before the first valid confirmation, permanently locked afterward; each person
chooses their own shop once (after lock, optionally after completion); both
confirmations plus two fresh photos before completion. Keep all existing streak
and recovery limits. Polls allow changing the one selected answer; aggregate
results appear after voting without voter identities. Implement in-app activity,
server-persistent read state and red unread dots; no OS push was requested.

Implementation defaults are explicitly documented/reviewable in the contract:
2–4 poll options, existing1000-character text limit,10-minute camera/photo
window, existing120-second paired GPS freshness/100m proximity/<=50m accuracy,
100m building geofences, flame milestones1/3/7/14/30. No wider avatar readership,
moderator powers or anonymous Community are introduced.

The leader supplies Xiao Chi Bu (campus McDonald's), FamilyMart Shuimu and
Fengyun building. Ship sourced building coordinates and local configuration;
on-site GPS testing remains outstanding. Do not substitute synthetic DEMO
coordinates or invent menus/prices. Preserve V1 history/credit/albums; pending
V1 meals require cancel/reinvite; historical albums become read-only under the
camera-only requirement. No automatic conversion to invented GPS/photo proof.

Latest explicit steering (English translation): “add them now, but temporarily
disable GPS confirmation so I can test in the dorm”. Configure the local app for dorm testing:
server-owned per-meal test provenance, no location permission, both participants'
confirmation plus two camera photos, clear test labels, unchanged local streak
policy. Restoring GPS never relabels old test meals. The core server defaults to
GPS; local development config opts into the temporary test mode. This authorizes
adding these venues and preparing the local configuration/database with a backup;
it does not authorize resetting private data.

### Publish development snapshot for teammates — 2026-10-14

The leader explicitly asks to push the current project to GitHub and explain how
the other members clone it for feature development. This authorizes committing
and pushing the current workspace snapshot plus teamwork materials to a new
review branch, `team/development-baseline`; main is left unchanged. The existing
uncommitted feature work is preserved in the snapshot, not reset or overwritten.
This does not approve merge, release, unresolved product policies or public
deployment. A minimal onboarding fix allows the existing catalog importer to
accept the already implemented 0006 schema; no API, DDL or auth policy changes.

### Three-person teamwork and milestones — 2026-10-14

The leader directly requests repository cleanup, feature ownership for three
developers using separate AI assistants, an independent-development workflow and
a milestone plan. Final date was explicitly corrected from 27 November back to
**27 December 2026**. Proposal is **31 October**, with a target of **50% Core MVP**;
first pitch requires **MVP on 24 November**. See [ROADMAP](docs/ROADMAP.md) for
proposed evidence gates; weights are a planning proposal, not measured progress
or a course grading metric.

This assignment covers documentation/index cleanup, file ownership rules,
scoped agent instructions, local scope-check tooling and removing tracked cache
from the Git index while preserving local files. A/B/C names and GitHub handles
remain unassigned. Existing Food / Accounts-Social / Together ownership is retained.
It does not settle existing nutrition/retention/privacy OPEN decisions, authorize
runtime contract changes or approve every future extension. Cross-feature runtime
extraction is a separately reviewed plan in
[FEATURE_OWNERSHIP](docs/FEATURE_OWNERSHIP.md); no routes/API/schema moved here.
No automatic push, merge, public deployment, original saved-DB upgrade or Git
history rewrite. Preserve unrelated uncommitted work for its owners' review.

### Username/password accounts — 2026-10-11

The leader directly requests registration and login using only username and
password. Email and display-name inputs are removed from both account forms;
new profiles default their display name to their normalized username and remain
editable afterward. This supersedes email-required local registration.

Implementation uses 3–30 ASCII letters/digits/dots/underscores, starts with a
letter or digit, and trims/lowercases usernames. Existing password length,
Argon2id hashing, stable IDs, session handling and authorization remain unchanged.
Legacy accounts can log in using their previous email in the username field.
The existing unique SQLite `users.email` column remains the storage identifier,
mapped as `User.username`, preserving accounts/data without a migration.
Profile responses expose `username` instead of `email`; auth requests require
`username`. Optional API `display_name` is retained for existing integrations,
but neither account form asks for it. No Firebase/Google/Supabase integration,
paid service, wider data access or original saved-DB upgrade is part of this task.

This direct assignment authorizes the Medium-impact Auth/client/API changes.
Review before integration; no merge/push/public deployment.

### Friend, Follow and Social audiences — 2026-10-11

The leader explicitly approves reciprocal friendship using a personal code/QR,
recipient acceptance, unfriend and block. A subsequent instruction adds independent
one-way Follow for posts, while Eat Together and Shared Memories require Friend.
Follow does not become friendship even when both people follow each other.

Social audiences are Private, Friends and Public/Community. Community means every
signed-in BITE account; NTHU membership is not verified, and anonymous Internet
access is not approved. Existing posts remain private; owners explicitly select
or change audience. Followers receive Community posts only. Friends can read a
friend's Friends/Community posts; Private remains owner-only. Feeds preserve the
existing newest-first order. Friend and Follow lists are independent.

The direct feature assignment authorizes additive Social relationship tables,
post audience contracts/client UI, and the necessary Together integration.
Audience expansion and the current-friend condition on shared albums are High
privacy impact. Unfriend/block removes current Friends/album access but retains
historical records; reconnecting restores participant access. Block removes the
friendship and both follows, hides both users' posts from each other and prevents
new requests/meal actions. Unblock never restores connections automatically.
Past sessions/streak history remain participant-readable and cancellable where
previously permitted; shared album reads require current friendship as well as
session participation. No other friend gains access to a pair's album.

See [FRIENDS-SOCIAL.md](docs/features/FRIENDS-SOCIAL.md). This supersedes earlier
own-only Social and participant-only album-reader rules for this assigned slice.
Own avatar reader policy, nutrition/day retention, shared memory edit/delete,
likes/comments and moderation operations remain OPEN. Community implementation
does not authorize a public deployment or establish readiness for broad release.
No GitHub Issue was supplied; use the direct assignment/task ID FRIENDS-SOCIAL
on the existing branch and preserve previous work for review.

### Instagram refinement - 2026-10-11

The project leader explicitly rejects green and requests an Instagram-like
interface throughout the app. The earlier green/red/purple requirement and
screen appearance references are superseded by white/black surfaces, neutral
separators, square photo grids, compact controls and sparse pink/purple branding.
This authorizes Medium-impact shared design-token/component/navigation appearance
changes, with routes, APIs, schema and privacy policies unchanged. See
[UI-INSTAGRAM.md](docs/features/UI-INSTAGRAM.md). The prior apple-design instruction
still applies to interaction quality where compatible with the latest appearance.
Nutrition, daily-plan retention, partner avatar readers and licensed food imagery
remain OPEN; this visual instruction does not resolve those choices.


### UI and feature requirements refresh — 2026-10-11

Subsequent instructions authorize implementing these updates and explicitly
select `apple-design` for frontend work. This supersedes the earlier docs-only
scope for that implementation task. See
[UI-REFRESH-IMPLEMENTATION.md](docs/features/UI-REFRESH-IMPLEMENTATION.md) for the
Medium-impact additive own-avatar API/schema and visual changes. Own-avatar
mutation/access is common to both proposed reader choices; wider partner access
and the nutrition/retention/asset questions below remain unanswered. No OPEN
choice is recorded as resolved by elapsed time or a preselected option.

The project leader explicitly requested changes to project requirements:

- White background with pastel green, red and purple accents.
- Social takes its layout direction from Instagram Home; Discover from
  ShopeeFood; Planner from MyFitnessPal; Together and Memories from Locket
  and Strava. These are design references, not new service integrations.
- Profile must support an avatar.
- Planner must display nutrition for the plan selected for a day.

These requirements supersede earlier generic/warm-white layout guidance.
The revised [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md),
[PRODUCT_SCOPE.md](PRODUCT_SCOPE.md) and
[detailed refresh specification](docs/features/UI-REFRESH.md) define the target.
This assignment updates documentation; the current UI, avatar and daily
nutrition implementation are not thereby complete or runtime-verified.

The detailed breakdown records implementation requirements and proposals;
exact hex values remain proposed. Existing private Social visibility, Together
rules and participant-only Memories remain binding. An Instagram-like layout
does not resolve friends/follows, public sharing, moderation, likes or comments.

Before implementing affected contracts, resolve the following with their owners:

1. Avatar readers: owner-only initially, or also confirmed Together partners?
   Recommendation: owner-only first; wider access requires an explicit policy.
2. Nutrition data: reviewed source-backed per-serving records, with separately
   labeled synthetic fixtures for demos. Exact providers, serving definitions,
   optional nutrients and verification/update process need approval.
3. Daily plans: recommendation is one private saved selected plan per user and
   Asia/Taipei date, replaceable by its owner. Retention/history, any consumption
   tracking and nutrition goals remain OPEN; goals are not needed for totals.
4. Discover photographs: approved, licensed/local assets and their provenance;
   API/schema/media ownership must be reviewed before adding dish images.

Avatar, nutrition and saved-day API/schema designs require impact review before
coding. No new endpoint, migration, dependency or cloud service is approved by
an example or implied by these reference apps.

### MVP implementation approvals — 2026-10-10

Project leader approved directly in MVP-COMPLETION and follow-up answers:

- Explicit synthetic DEMO catalog, separated/labeled; no verified campus claims.
- Shared UI token/icon implementation within the agreed visual direction.
- Together completes only after both participants confirm. No automatic expiry;
  either participant may cancel before completion; one pending invitation per pair.
- GPS: maximum 100m separation, each accuracy <=50m, server-received locations
  no older than 120s. Mutual confirmation still required. Manual fallback remains
  a distinct, unverified declaration of presence; GPS is not identity proof.
- Recovery consumes a use only upon successful valid check-in completion; adds
  one count; only credited events move the 72h deadline. Usage month is computed
  in Asia/Taipei at server completion time. Two uses/month/pair; 48h grace.
- Private own-post Social scope may ship while broader sharing/moderation stays OPEN.
- Credentials are disposable local test-only; remove tracking/rotate locally;
  no history rewriting or force push.

These approvals supersede the corresponding OPEN entries below for this MVP.
Memory shared editing/deletion and broad Social visibility remain OPEN.

1. **Shared Memories ownership/editing:** shared editing vs individual contributions vs creator-only. Default suggestion: shared album, individual contributions.
2. **Together GPS thresholds:** max distance, accuracy threshold, location freshness, and definition of manual fallback. Never claim GPS establishes real-world identity/colocation with certainty.
3. **Together session lifecycle:** expiry/cancellation; who can invite; duplicate overlapping sessions; check-in separation for *session creation* (independent of 3h streak credit).
4. **Recovery edge cases:** when exactly a use is spent, whether unused one-tap activation can expire without charge, month-boundary handling, how a streak counts after window ends.
5. **Streak count semantics after recovery:** whether recovered check-in increases visible count by one (suggested), and how non-creditable valid sessions affect the 72-hour continuity timer (suggestion: explicitly define as credited sessions only to prevent farming).
6. **Social scope specifics:** friends vs follows, post visibility, social feed ordering, moderation rules.
7. **Exact MVP food data:** canteens, menu update process, nutrition claim policy; calories only if trustworthy.
8. **UI details:** exact color hex codes, accessibility contrast validation, icon set and shared UI library.

Resolve an OPEN question in a GitHub Issue/PR discussion and record the signed-off outcome here. Agent-generated defaults must never silently become policy.


### Accounts and Together reform - approved direct assignment, 2026-10-18

The leader explicitly authorizes coordinated repository-wide implementation of
accounts, privacy, directed follows/restrictions/reconnection, opt-in one-to-one
food matching, chat/Bibi, friend-created groups, meal plans and attendance.
Task ID: SHARED-ACCOUNTS-TOGETHER; no GitHub Issue was supplied. Continue the
existing feature/accounts-together-reform branch and preserve unrelated work.
No push, merge, deployment, database reset or destructive migration is authorized.

This supersedes independent accepted Friend records: friendship now means two
active directed follows. A private recipient must approve a follow; public
conversion approves valid pending requests with explicit UI acknowledgement.
Match alone never follows or grants private Social content access. Hard blocks
remain stronger than reconnection. End connection stores a directed stable-ID
restriction: the owner can deliberately search a minimal shell and request
reconnection; recipient consent alone removes that owner's restriction and
creates mutual follows. A reverse restriction or either hard block prevents it.

The requested white/pastel green/red/purple palette supersedes the earlier
no-green rule for this task. Existing shared tokens remain the foundation;
Bibi is code-native cream bun artwork with a green leaf and static accessible
poses, without an external image service or motion dependency.

New planned meals use per-account RSVP and explicit self-confirmed attendance,
without claiming GPS proof. Existing V1/V2 GPS/camera/test provenance and history
remain intact. Both credit paths share the existing 3/day, 3-hour spacing,
72-hour continuity, 48-hour recovery grace and 2 recoveries/month policy.
Counterproposals preserve an agreed plan until the changed plan is accepted.
Group changes require the proposal participants to reconfirm; group attendance
credits only actual confirming participants. See the implementation report and
[contract](docs/features/SHARED-ACCOUNTS-TOGETHER.md) for precise defaults and tests.
