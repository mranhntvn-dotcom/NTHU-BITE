# NTHU BITE — product and feature map

NTHU BITE helps NTHU students choose meals, plan around a budget, share food and
find company at a campus table. It is an Expo/React Native/TypeScript client with
a Python FastAPI modular monolith, local SQLite and protected local image storage.
The current product direction is the selected Club prototype with richer colors,
local typography and web GSAP/native motion. Source head is schema0014; this is
not a claim about saved data, release acceptance or verified student membership.

## Connected user journeys

| Area | Current behavior | Authority / limits |
| --- | --- | --- |
| Discover | Catalog search/filter/sort; Bibi interprets requests; dish detail opens explicit planning, logging or sharing | Real catalog records and provenance; unknown photos/nutrients never invented; local parser default |
| Planner | Server-generated budget/diet plans; saved days; explicit actual meal journal; repeat-day actions | Planned does not mean eaten; numeric coverage and actual spend remain distinct; no health score |
| Feed | Blogs, questions, polls, likes/comments and explicit audience; fresh-camera photobooth preview/publish | Only me/Friends/Community policies; capture tickets; original consent preserved on uncertain retry |
| Table | Create/join/leave/cancel meal parties; member chat; timed self-attendance; preserved dating/history | Atomic capacity/ownership; joining explains chat access; self-confirmation is not presence proof |
| Profile | Identity/avatar/preferences, food passport, meal tickets, CP/badges, private heatmap and opt-in ranks | Server-derived activity; explicit ranking consent; canonical privacy/blocks/restrictions |

## Shared boundaries

Accounts use local username/password authentication and stable IDs. The backend
validates identities/inputs/references and enforces authorization on protected
operations. Media remains private and authorization is checked at read time.
Bibi never invents menu facts; optional Gemini configuration stays server-only.
No paid/cloud service is necessary for the local app. Five stable route identifiers
are retained despite display labels evolving to Discover, Planner, Feed, Table,
Profile. Main policies and unresolved choices live in [Decisions](../DECISIONS.md).

## Implementation versus acceptance

Source-backed local workflows exist, but native camera/GPS/performance, full
anti-cheat, verified faculty/SSO, real vendor nutrition, push/widgets and broad
public deployment are not established. Four-frame composite export and QR aid
remain undelivered. Old checkpoint percentages/test counts cannot establish
current completion. Use [current handoffs](README.md#current-work-and-acceptance)
and fresh verification for the branch under review.

## Read next

- [Run the app](RUNNING.md), [ownership](FEATURE_OWNERSHIP.md), [workflow](../TEAM_WORKFLOW.md).
- [API](API.md), [schema](SCHEMA.md), [OpenAPI](openapi.json), [architecture](../ARCHITECTURE.md).
- [Design system](../DESIGN_SYSTEM.md), [roadmap](ROADMAP.md), [product scope](../PRODUCT_SCOPE.md).
- [Dated detailed description](archive/reports/APP_DESCRIPTION-before-club-refinement.md)
  preserves the older narrative as history, including now-superseded policies.
