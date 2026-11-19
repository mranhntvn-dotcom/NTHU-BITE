# Accounts and Together reform

Direct assignment, 2026-10-18; task ID SHARED-ACCOUNTS-TOGETHER. The leader's
explicit repository-wide authorization covers High-impact account/privacy,
Social, Together, schema, API, client and integration changes. No push, merge,
deployment, database reset or destructive migration is authorized.

This assignment supersedes the independent Friend system and the earlier
no-green visual rule. Friends are derived from two active directed follows.
Legacy accepted friendships migrate to those follows; legacy pending requests
migrate to pending directed follows without approval. Existing follows remain
one-way. Legacy friendship records remain historical, never authoritative.

Account privacy gates all non-owner Social reads in addition to post audience.
Owner-only posts remain owner-only. Private accounts expose only a minimal
search shell until follow approval. Public conversion explicitly approves valid
pending follows; hard blocks and directed restrictions always win.

End connection stores a directed, stable-ID restriction. Both directions lose
content/contact privileges; its owner alone may deliberately search the other
person's minimal shell and request reconnection. Search never lifts it. Only
recipient acceptance with mutual-follow consent removes that one restriction.
Hard blocks or an independent reverse restriction prevent reconnection.

SQLite write transactions serialize state transitions. Queue membership and
unique active-match slots prevent duplicate matching across workers. Matching
uses private mutual age/gender filters and normalized catalog-ID food overlap;
it never creates follows. Mutual follows promote the existing match/chat to
friend status and release matching slots.

REST polling supplies chat, queue and invitations. Server-side membership and
current relationship checks run on every operation. Idempotency keys identify
messages, activities, meal proposals and group invitations. Bibi is a local
template host; secret answers are withheld until all eligible participants answer.

New meal planning uses explicit per-person RSVP, immutable proposal versions and
self-confirmed attendance after the scheduled time. No GPS proof is claimed.
Existing camera/GPS meals and historical streak events remain intact. New pair
and group credit reuses the 3/day, 3-hour gap, 72-hour continuity, 48-hour recovery
window and 2 recoveries/month policy. A shared credit ledger prevents double
credit. Hiding ends the pair's current streak without deleting history; reconnect
does not restore it. Group credits apply only to confirmed attendees, and new
members never inherit past attendance.

Planned files: Auth/Social models, interfaces/routes; new Together models,
services/routes; additive Alembic revisions; notifications and media policy;
typed client, ConnectionsPanel, Profile, Together and chat routes/components;
regression/integration tests, generated OpenAPI and task handoff/report.
No new infrastructure, paid APIs or production demo accounts are needed.

Validation: fresh and populated schema upgrades; account/privacy/media matrices;
directional hide and reconnect including indirect access; queue concurrency and
ranking; chat/secret-answer authorization; group revalidation; meal RSVP and
idempotent attendance/streak; complete backend suite, Ruff, client tests,
typecheck/lint and web export. Native camera/keyboard/motion checks require a device.
