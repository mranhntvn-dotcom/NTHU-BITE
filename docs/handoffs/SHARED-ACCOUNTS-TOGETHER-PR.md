# PR draft: Reform accounts and Together around directed follows and private connections

Accounts previously kept Friend separate from Follow and Together only supported
accepted-friend camera/GPS meals. This change derives friends from mutual approved
follows, adds private follow requests and persistent directed hiding with explicit
reconnection consent, and applies current access policy to Social, media, chat,
groups, old meals/streaks and notifications.

Together now supports opt-in food matching without browsing/swiping, one active
match slot, authenticated chat/Bibi, friend-created invitation groups, versioned
meal plans, individual RSVP and self-confirmed attendance. New and historical
meal credit share the existing streak/recovery limits and an idempotency ledger.
The same matching chat is promoted when both follows become approved.

Local follow-up: the login health gate now accepts revision 0010. Explicit local
demo tooling seeds fictional personas and credited imported public food samples,
with an optional one-person-at-a-time queue helper. Image uploads consistently
allow 5 MB without the 16 MP application ceiling or fixed thumbnail reductions;
authenticated media access and metadata removal remain. Source data/credentials
stay ignored. See [local demo handoff](LOCAL-DEMO-MATCHING.md) for actual checks,
including the Windows IPv4 test restriction and unrelated broad Ruff findings.

Additive migrations 0008/0009/0010 preserve legacy accounts, follows, pending requests,
blocks and historical meal/streak data. The launcher backs up before upgrade.
New private media remains authenticated; no cloud or paid AI service is required.

Validation: 172 backend tests, 47 client tests, typecheck, lint, Ruff, web export,
6 new and 11 V2 browser checks, additive migration and real TCP startup smoke passed.

Remaining limits: see [docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md](../archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md).
Native hardware acceptance and human cross-owner review are still required.
No merge, push or deployment has been performed. The scope gate reports broad
pre-existing origin/main divergence plus explicitly authorized cross-owner work;
its policy/base were not changed to hide that result.
