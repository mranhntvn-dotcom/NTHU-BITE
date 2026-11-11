# Publish current Social/Together V2 development snapshot

The shared development branch gains camera Social posts, Question/Blog/Poll,
likes/comments, private persistent notifications, avatar crop and venue-bound
two-photo Together meals. The existing streak rules and current friendship/
audience restrictions remain enforced by the server. Local dorm mode explicitly
labels tests and temporarily removes GPS; sourced NTHU venues/shops are included.
Migration0007 preserves legacy history. Updated product/progress documents explain
the implemented scope and remaining physical-device/GPS acceptance.

The leader separately authorized clearing this machine's test accounts/activity/
media and DEMO catalog, with an ignored private backup. Local test data is not
part of the snapshot. SQLite journal files are now ignored. Browser publication
checks wait for the creation response before inspecting the feed.

Validation: 153 Python tests, Ruff, 42 client tests, TypeScript/ESLint, 31 script
tests (one expected skip), clean test/normal web exports, real-HTTP startup smoke
and 11 rendered browser workflow checks. Local reset preserves exact real venue/
shop rows and passes SQLite integrity/FKs; all user/activity/media data is empty.
Removed 1.31 GB of old cache plus generated artifacts. Discover/Planner now need
explicit reviewed dish imports; synthetic source fixtures remain for tests.
See [the publication handoff](../../handoffs/TEAM-PUBLISH-002.md) for evidence/limits.

Single-owner scope gates against origin/main fail for the preexisting coordinated
baseline plus this multi-feature snapshot; no exemptions hide the scope. Review
the feature contracts and migration before integration. No merge to main, force
push or public app deployment is part of this publication.
