# Account and Together product refinement

Direct assignment: implement Food Passport, match reveal, Bibi Secret Menu, Meal Tickets,
food stories, Our Table, and functional account personalization. No Issue number was assigned.

## Constraints and design

- Preserve the dirty workspace and all existing accounts, follows, media and streak history.
- Existing Social access policy remains authoritative, including directed hide and hard blocks.
- White surfaces, near-black typography, restrained green and purple accents; existing tokens,
  components and native typography. Passport and tickets provide the distinctive moments.
- Animate the first real match reveal only; respect system and account reduced-motion settings.
- Account settings are stored server-side. Notification switches affect delivery, not access rights.
- Profile sections have explicit audiences. Private accounts and restrictions always take precedence.
- Secret Menu uses the existing server-held activity answers and expiry. No AI service is needed.
- Meal Tickets require at least two confirmed attendees. Public sharing requires every attendee's
  explicit consent and current profile access; newly confirmed attendees require fresh consent.
- Our Table is for existing group members. Votes never imply a meal RSVP or attendance.
- Existing streak timing, recovery, attendance and credit ledger rules remain unchanged.

## Work log

- [x] Read repository rules, ownership, architecture, existing implementations and design skills.
- [x] Inspect auth/session, Social policy, conversations, activities, meal attendance and migrations.
- [x] Add additive migration and validated personalization/profile APIs.
- [x] Implement Secret Menu, real match reveal receipt, tickets and group board APIs.
- [x] Connect profile, settings, chat and planning interfaces, including loading/error states.
- [x] Add authorization/state-transition tests; run full backend and client checks.
- [x] Upgrade the local database with a private backup and restart the local services.
- [x] Exercise browser integration; update implementation report and handoff with actual evidence.

## Resume instructions

Final local evidence: **203 backend tests, 51 client tests**, typecheck/ESLint/Ruff
and web export passed. The new refinement browser suite passed **8 workflow groups**;
existing matching/groups passed **6**, Social/Together V2 passed **11**, with no
uncaught page errors. Browser workflows use compiled Expo and real disposable
FastAPI/SQLite through the stdio bridge. Full browser HTTP/CORS acceptance remains
blocked by ERR_NETWORK_ACCESS_DENIED even after escalation. Separate real TCP
startup/auth/catalog/planner/profile/revocation smoke passed. Utility tests:
30 passed, one expected skip. See the handoff for intermediate failures and fixes.

The earlier phase upgraded the saved DB to 0011 with row-preservation/integrity/FK
checks and a private backup. This completion follow-up did not remigrate or reset
saved data. The verified local backend was restarted to load the final source;
health is ok/0011/test, served OpenAPI has 95 paths and the catalog-ID bound,
and Expo status is running. Native hardware acceptance remains outstanding.

Start with git status; preserve existing changes. Read this checkpoint and IMPLEMENTATION_REPORT.md.
Use backend/.venv, existing Expo dependencies and local services on ports 8000/8081. Runtime notes
and credentials belong in ignored .cache/.local, never source control. Do not reseed relationships.
The local refinement gates above are complete; human cross-owner review, native
hardware/release QA and full browser HTTP acceptance remain separate. Do not
interpret this as whole-MVP, GPS, merge or public-release acceptance.
