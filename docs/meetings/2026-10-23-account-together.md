# Weekly Meeting Notes — Account and Together

**Reporting week:** 19–23 October 2026  
**Prepared:** 23 October 2026  
**Status:** Discussion draft; meeting time, attendees and reviewers to be recorded by the team  
**Scope:** Recent Account/Together work, remaining acceptance and shared-pet proposal

These notes summarize the current local workspace and the latest completion evidence,
recorded on 18 October. They include work carried into this reporting week; they do
not establish that those changes were implemented during 19–23 October. The work is
on `feature/accounts-together-reform`, with extensive uncommitted changes at HEAD
`46b1f79`, and still needs cross-owner integration review.

## 1. Agenda

1. Review Account and Together changes and outstanding validation.
2. Discuss a playable shared-pet experience inside Together.
3. Agree priorities, owners and decisions needed before implementation.

## 2. Recent progress reviewed

### Account

| Area | Current local implementation | User benefit |
| --- | --- | --- |
| Identity and profiles | Username/password accounts, editable profile/avatar, other-user Bio pages and permitted avatar reads | A consistent identity across Social, chat and Together |
| Connections and privacy | Mutual active follows define friendship; private follow approval, blocking, end connection and consent-based reconnection | Clear control over who can see content and make contact |
| Food Passport | Favorite dishes, shops to try, invitation line and food stories, with audience controls | Profiles offer a natural starting point for meeting and eating together |
| Personalization | Persistent Bibi suggestions, match introductions, reduced motion, default post audience and in-app notification preferences | Settings affect the actual experience and survive reloads |

Recent fixes include unavailable Passport selections, strict catalog-ID validation,
profile state when switching people, and recovery from temporary transport errors.
Matching remains opt-in and does not grant access to private Social content.

### Together

| Area | Current local implementation | User benefit |
| --- | --- | --- |
| Matching and chat | Opt-in food-based matching, matching-card consent, authorized chat and match introduction receipts | Meet someone through shared food interests and continue the conversation |
| Bibi activities | Local template host and Secret Menu; answers remain hidden until everyone finishes | A playful way to break the ice without a paid AI service |
| Groups and Our Table | Friend invitations, accepted membership, food suggestions and voting | Groups can choose what to eat together |
| Meal planning | Versioned proposals, individual RSVP and explicit attendance | Agreement, intention to attend and actual confirmation are separate states |
| Meal Tickets | Keepsakes derived from completed meals with at least two confirmed attendees; public sharing requires every attendee's consent and current access | Shared meals produce a tangible memory |
| Streak and Memories | Existing GPS/camera sessions, protected albums, credit history and recovery coexist with newer planned meals | Previous shared experiences remain available under their access rules |

Planned-meal attendance is self-confirmed and is not GPS proof. Historical V2 uses
its separate confirmation/photo requirements; the last recorded local setup was
explicitly labeled dorm test mode. Bibi currently has visual poses and hosted
activities, **not persistent pet care, inventory or evolution**.

Sources: [reform contract](../features/SHARED-ACCOUNTS-TOGETHER.md),
[refinement contract](../features/ACCOUNT-TOGETHER-POLISH.md),
[Account implementation](../../backend/app/modules/auth/customization.py),
[Together hub](../../apps/client/src/components/TogetherHub.tsx) and
[Bibi artwork](../../apps/client/src/components/Bibi.tsx).

## 3. Validation and remaining gaps

The latest [completion handoff](../handoffs/ACCOUNT-TOGETHER-POLISH.md), dated
18 October, records 203 passing backend tests, 51 passing client tests, passing
typecheck/lint/Ruff and web export, eight refinement browser workflow groups,
six matching/group workflow groups and 11 Social/Together V2 checks. These are
historical results, not tests rerun for this report.

Browser workflows used compiled Expo UI with disposable FastAPI/SQLite through
a stdio bridge. Full browser HTTP/CORS acceptance was blocked by network access
denials; separate real TCP startup smoke passed. Physical iOS/Android, native
session storage, camera/GPS and a two-device meal rehearsal remain outstanding.
Cross-owner review and a reproducible integrated candidate are also pending.
No current MVP completion percentage is established.

## 4. Product discussion: a shared pet inside Together

**Direction explicitly requested by the leader on 23 October:** both friendship
pairs and groups should have a pet they raise together. This records the requested
product direction; the rules and delivery plan below remain proposals.

**Working title: Bibi's Table.** A pair or group has its own small pet home inside
Together. Opening Together shows the pet, its current growth and the next shared
activity. Friends can feed it, play with it and gradually decorate their table.
Matching, meal planning and shared memories provide activities around that home.

**Proposed loop:** plan a meal → complete an eligible shared meal → receive pet
food → feed the shared pet → see it grow and unlock a table decoration → plan
the next meal together. Pet progress persists across visits and devices.

The memorable moment is a shared result: after a meal, both friends return to the
same pet, see it enjoy a snack and discover a new appearance or decoration. A group
can watch its table become a small record of meals its members enjoyed together.
Meal Tickets remain under their existing consent rules; pet unlocks can use
generic artwork without publishing private meal photos or participant names.

### Proposed first playable scope

| Element | Small initial version |
| --- | --- |
| Shared homes | One pet per eligible friendship pair and one per group; separate inventories and progress |
| Character | Reuse Bibi's visual identity; one species and three visible growth stages |
| Care | Feed from the shared snack inventory, pet for a reaction, and play a short game |
| Mini-game | “Snack Catch”: a 10–15 second round where players choose a lane to catch falling snacks; replayable for fun, with no progression rewards from the client score |
| Progression | Eligible shared meals supply growth resources; milestone growth unlocks a small table decoration |
| Presentation | Pet home embedded in Together, with a focused play view; retain access to chats, invitations and meal planning |
| Accessibility | Respect device/account reduced motion; provide a simple untimed play alternative and labeled controls |

The pet should remain welcoming after an absence: proposed care has no death,
lost levels or hunger punishment. A broken streak does not erase pet growth.
The game can be enjoyed between meals without requiring a new match. Pair and
group pets are the intended scope; implement one complete path first, then reuse
the reviewed model for the other.

Later candidates, after the first playable version: coordinated two-player games,
more species, seasonal decorations and visits to another table. These are outside
the proposed first slice.

### Rules to resolve before coding

| Decision | Proposal for discussion | Approval / input needed |
| --- | --- | --- |
| Pair eligibility and creation | Explicit opt-in by both mutually following friends; a temporary match alone cannot create a shared pet | B + C + leader |
| Group adoption | Active group members opt in; membership and adoption rules are specified before rewards begin | B + C + leader |
| Meal eligibility | Reward only a canonical server-accepted completion with at least two confirmed participants belonging to that home; invitations/RSVPs give no food | C; review with B |
| Reward caps and overlap | Define per-home caps and whether the same meal can reward a pair pet and a group pet; reuse completion events without changing streak credit | C + leader; quantities OPEN |
| Shared spending | Feeding is atomic and visible to all carers; decide who may spend snacks or change decorations | C + group/account owners |
| Leaving or ending a connection | Stop access immediately under current restrictions; preserve records while archive, remaining-carer and rejoin rules are agreed | B + C + leader; lifecycle OPEN |
| Visibility | Home access limited to eligible carers; private by default, with no pet-based route around account/media restrictions | B + C |
| Test provenance | Keep dorm-test and self-attested origins explicit; decide which may earn demo rewards without calling them GPS-verified | C + leader |

Use the existing FastAPI/SQLite stack. Growth, resources, membership and reward
deduplication belong in Python; a proposed unique reward record per home and
source event prevents retries from farming food. Shared feeding must prevent two
devices spending the same last snack. Offline play can show local reactions;
persistent rewards and spending require server confirmation. No cloud, paid AI,
game engine or large new dependency is required by this proposal.

Before implementation, write and review the pet contract, including API, additive
schema/migration, client types, privacy and lifecycle. Classify impact under
[TEAM_WORKFLOW.md](../../TEAM_WORKFLOW.md): compatible additions need affected-owner
review; privacy/navigation changes need leader and affected-owner plan approval.
The pet's reward amounts and ownership rules are not approved by these minutes.

## 5. Proposed action items and milestones

Role owners below follow the repository's A/B/C map; actual assignees and effort
estimates must be agreed in the meeting. Dates are proposed targets, not commitments.

| Priority / target | Action | Proposed owner | Reviewable outcome |
| --- | --- | --- | --- |
| P0 · 24–30 Oct | Rehearse Account/Together on two devices, including logout/restart, private access denial, meal completion and recovery | B + C | Logs, known limitations and a candidate commit selected for review |
| P0 · by 31 Oct | Prepare Proposal evidence and demonstrate the current Account/Together journey | B + C + integrator | Working demo/backup and an honest implemented-versus-proposed feature list |
| P1 · by 31 Oct | Review pair/group pet ownership, rewards, lifecycle and a small interaction mockup | C leads; B and leader review | Reviewed contract or an explicit unresolved-decision list |
| P1 · 1–10 Nov, after approval | Build one complete pair-pet loop, then group-pet support using the same model | C; B supports access rules | Two accounts see the same persisted pet; group members can share care |
| P1 · 11–17 Nov, if core gates permit | Add Snack Catch, growth presentation and limited decorations; validate retries/concurrency | C; A reviews | Playable demo plus reward, spending, membership and migration tests |
| P0 · 18–24 Nov | Freeze pitch features and rehearse the reviewed MVP | Team | Stable first-pitch candidate; unfinished pet scope stays explicitly deferred |
| After pitch → 27 Dec final | Use feedback to select a small pet extension and stabilize | Team | Accepted final demo with documented limits and a backup video |

Account's near-term priority is reliable sessions, profile/privacy behavior and
device acceptance. Together's priority is a reliable shared-meal journey, then
the shared pet as the proposed differentiator. Keep the pet backlog separate from
Core MVP scoring. Confirm the course's Python metric with the TA; server-side pet
logic alone does not establish the required percentage.

## 6. Review checklist for the next meeting

- [ ] Record attendees, meeting date/time, actual owners and accepted decisions.
- [ ] Review the integrated Account/Together candidate and device findings.
- [ ] Confirm pair-pet and group-pet adoption, access and departure behavior.
- [ ] Agree reward eligibility, caps, overlap and shared spending permissions.
- [ ] Review a first playable pet plan against available capacity before assigning implementation.
- [ ] Update the approved contract and decision record after human sign-off.

