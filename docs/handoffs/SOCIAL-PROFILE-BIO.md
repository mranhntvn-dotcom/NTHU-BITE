# View other users' Bio pages

Direct leader assignment on 2026-10-18. Added the authenticated `/person?id=...`
route, reusing the existing `connectionPerson` API and profile authorization.
The page shows display name, public handle, allowed avatar/bio, privacy and
connection state. Empty/loading/error/Retry states are explicit. Unknown,
blocked or restricted-recipient targets show a neutral unavailable state;
private unapproved viewers and restriction owners see only the existing minimal
shell. No department, private criteria, birth date or extra profile data appears.

`ProfileLink` provides accessible name/avatar entry points from Social posts,
comments, Connections and chat headers/member lists. Own identities open the
existing editable Profile. Parent sheets close before profile navigation, avoiding
an overlay blocking the new page. The profile's Manage connection action reuses
ConnectionsPanel; its dismissal refreshes profile permissions/data. Focus,
app resume and manual refresh revalidate with the backend. No extra polling of
large avatar media is introduced.

No backend production behavior, API contract, schema, migration or dependency
changed. Added a backend regression that checks a real nonempty bio through
public, private pending/approved/unfollow and directed-hide transitions. Existing
private endpoints are reused rather than creating a second profile system.

Validation commands and evidence are recorded in docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md.
19 relevant backend tests and 48 client tests passed. Typecheck, lint, web export,
scoped Ruff and whitespace checks passed. Five Bio browser checks and three
avatar browser checks passed with no page errors. The scope gate reports existing
cross-owner divergence; no base or ownership rule was changed.
Native device QA was not run. The existing web token store is memory-only, so
browser refresh still requires sign-in; this task does not change authentication
storage or promise session/deep-link restoration after a full reload.

PR description: Add a permission-aware person Bio screen and consistent
identity links across Social/Connections/chat. Reuse existing Person and avatar
policies, preserve minimal private shells and neutral denial, and close parent
modals on navigation. Keep the own editable Profile and five-tab navigation.
