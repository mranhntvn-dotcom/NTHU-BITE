# SHARED-TABLE-PROFILE-COHESION — fewer controls, connected Club spaces

**Owner:** Coordinated Social / Together / shared presentation  
**AI agent:** Codex, no delegated agents or new dependencies  
**Branch:** Existing `feature/accounts-together-reform`; no Issue was supplied  
**Date:** 2026-11-08  
**Status:** Ready for review after the checks recorded below

**Scope / base:** Direct follow-up to SHARED-TABLE-PROFILE. The leader explicitly
selects both Table and Profile and says there are too many buttons. Presentation
scope includes the feature routes, existing avatar/food-passport components,
a small shared Club control and browser checks. Existing mixed work is preserved.

## Summary

Profile is one connected member space: identity, bio, Club progress, character and
current outfit share a forest surface, with three text tabs joined to the content
below. Wide layouts place identity beside the character; mobile stacks them.
Wardrobe remains the prominent action. One labeled options menu holds editing,
layout preview, connections, private meal/activity destinations and settings.
Character rotation/static-mode controls move behind one labeled icon. The normal
About view of the synthetic account has at most eight controls, including its
three section selectors; content items can add their own contextual actions.

Wardrobe/collection options are selectable rows with a swatch and check, rather
than independent cards and Preview buttons. Poses use text selectors. Save keeps
its primary treatment; restore/cancel are quiet actions. The food passport uses
an embedded presentation and text edit action while keeping its audience rules.

Table is one connected board: a compact header, next-meal row, two text tabs,
filter summary and a separated list of clickable tables. It has one global
create action. Day/meal/canteen choices live in the Filters sheet. Joined chats
remain contextual text links; Inbox stays independent of matching. Each table and
conversation has a specific accessible action name, keyboard focus and a usable
touch target. No membership/attendance/wardrobe capability was removed.

## Changed files

- `apps/client/app/(tabs)/profile.tsx`: member composition, responsive layout and
  secondary/private options menu; existing editors and privacy are reused.
- `apps/client/src/avatar/CharacterStage.tsx`, `Wardrobe.tsx`: integrated character,
  compact controls and selectable appearance rows; existing renderer/state kept.
- `apps/client/src/components/TableLobby.tsx`: connected board, collapsed filters,
  table rows, simpler Inbox and contextual actions.
- `ClubControls.tsx`: shared text actions, section selectors and menu rows.
- `FoodPassport.tsx`: optional embedded presentation; other callers retain defaults.
- `e2e/table-profile.mjs`, `e2e/club.mjs`: real new menu/filter paths and regression
  checks. The pre-granted fake-camera fixture waits for permission resolution;
  clicking its transient Allow button could accidentally trigger capture as that
  same control changed. Capture also waits for an actual video frame rather
  than only the camera-ready event. Application camera behavior was not changed.
- `DESIGN_SYSTEM.md`, feature contract, this handoff and PR draft: current behavior.

## API / schema / security impact

No API, migration, dependency, authentication, sharing policy or token change.
Python remains the authority for table membership, permissions and outfit state.
Layout preview still hides owner-only content and controls. Example model/license
and the static failure fallback are retained. Original database SHA256 matches
the previous handoff; no DB migration/reset was run in this refinement.

## Actual verification

Evidence: ignored `.cache/profile-cohesion/`.

- TypeScript and ESLint pass without warnings.
- Client unit tests: **63 passed**.
- Web export and Android export pass. Physical native rendering was **not run**.
- Table/Profile browser flow: seven gates in reduced and normal motion, using
  disposable real FastAPI/SQLite. Checks include collapsed filters with effective
  query state, compact initial Profile, menu access to private content, table
  creation/join/chat, wardrobe persistence/cancel, preview and forced GLB failure.
- Club regression: **eight gates pass**, recorded in `club-browser/results.json`,
  including all five tabs at 320/390/768/1280/1440 px. An intermediate run reached
  a capture preview while waiting for Take photo due to the fixture permission
  race described above; it was investigated and the fixture was corrected.
- Live Metro/TCP API check passes: existing synthetic demo account, 3D readiness,
  Profile options opening/closing and collapsed Table filters. No page errors.
- Screenshots of mobile Profile/Table and wide Profile were inspected.
- Backend unit/API and Python script suites were **not rerun**: server, schema and
  Python source are unchanged. Prior counts are in SHARED-TABLE-PROFILE and are
  not claimed as new evidence here.
- Social/Together scope checks against `origin/main` correctly return nonzero for
  the pre-existing mixed/shared tree (4,692 paths at initial check). No exemption,
  base change or ownership reclassification was used. Human integration must split
  and review the mixed work; no commit/push/merge was performed.

## Python measurement and running preview

The existing whole-project source inventory still reports **more than 60% Python
by nonblank lines**, and approximately **38.6% by source bytes**. See
`.cache/profile-cohesion/source-metrics.json` for exact language/path counts.
The TA's grading definition remains unconfirmed; byte-based compliance is not
claimed. No padding or authored-source deletion was used.

Preview remains http://localhost:8081 with the existing isolated schema-0015
backend. Runtime/data paths and rollback copies are unchanged from
[SHARED-TABLE-PROFILE](SHARED-TABLE-PROFILE.md).

## Open items

Physical-device acceptance, actual NTHU garment assets, personal modeling and the
course grading definition remain unchanged follow-ups. This refinement addresses
the assigned visual hierarchy and cohesion; it does not invent new reward or
sharing policies. PR draft: `docs/archive/prs/PR_TABLE_PROFILE_COHESION.md`.
