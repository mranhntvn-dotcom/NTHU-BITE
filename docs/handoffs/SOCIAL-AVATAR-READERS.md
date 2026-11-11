# Other users' avatar visibility

Direct leader assignment, 2026-10-18. Other avatars were hidden by two concrete
causes: Auth's image route required the viewer to be the owner, and Social/people
responses did not expose a viewer-authorized avatar path. The client supplied
only the signed-in author's avatar in posts and no path for connection cards.

Auth's module interface now exposes `visible_avatar_path`, delegating to Social's
existing profile policy. Metadata and binary reads use that same current policy:
authenticated public-profile readers and approved private followers are allowed;
either direction of block/restriction denies. Owner-only mutation and neutral
401/404 behavior remain. Matching alone does not reveal a private account avatar;
the independently consented matching-card photo remains accessible to the match.

Additive nullable avatar metadata is included in people/search/follow lists,
posts/comments and conversation members. The existing authenticated BiteAvatar
component now renders those paths in Social, comments, Connections, direct chat
headers/list entries and member lists. Missing/denied avatars retain initials.
No database migration, new dependency, static public media route or token URL.

The new API tests cover cross-user reads without mutation privileges, feed/person/
comment metadata, private pending/accepted/unfollow transitions, both directions
of hard block/hide, minimal reconnect shells, cached old URLs, removal/replacement,
and private-avatar separation from active matching. Existing owner-only read
expectation was updated for the explicitly approved public-reader behavior;
mutation and denial assertions remain and are expanded.

The live browser check `node e2e/avatars.mjs` uses the existing local demo without
changing its relationships, verifies another author's photo in Community and
Search/Add your friend, and checks bearer headers/no token URLs. Screenshots and
report: `.cache/avatar-readers-web/`. The backend was restarted to serve the fix.
Final checks: 182 backend tests and 48 client tests passed; typecheck, lint, web
export, scoped Ruff and whitespace checks passed. Three real browser checks
passed with no page errors. Native hardware QA was not run. The required scope
gate returned 1 for the authorized cross-owner work and existing origin/main
divergence; output is `.cache/avatar-readers-scope.txt`. No policy/base change.
See docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md for exact commands and evidence.

PR description: Fix missing cross-user avatars by returning permission-filtered
paths and authorizing profile-eligible readers on the existing binary endpoint.
Reuse BiteAvatar across Social/Connections/Together while preserving private
followers, restrictions, owner-only mutations and separately consented match photos.
