# Handle extreme Table dates and verify Table/Profile acceptance

A valid `date=9999-12-31` Table filter raised an unhandled date overflow. Calculate
the exclusive upper bound without constructing year 10000, preserving ordinary
Taiwan-local day handling and the existing empty-page response.

Add 16 Python acceptance cases for concurrent seats/create/outfit saves,
attendance boundaries, cancellation, chat access, follow/block/restriction media
permissions and owner-only journals/activity. Add three rendered browser gates
for lost-response retry without duplicates, three-account membership/chat and
long-content/private-profile behavior. Generate synthetic banner inputs on demand
so the existing banner browser suite runs without an earlier ignored cache.

Resolve 26 existing Table/Profile lint errors with limited line wrapping and
import grouping, including import-only updates in main/migration registration.
No API, schema, dependency, navigation or privacy-policy change.

Validation: integrated runner passes 308 backend, 34 script (3 Windows-only skips)
and 63 client tests, Ruff, TypeScript and ESLint. Web/Android exports, Table/Profile
(8 gates in each motion mode), banner (6), Club (8), new acceptance (3), real TCP
startup smoke and local character validation pass. Saved DB hash is unchanged.
Screenshots were inspected. Evidence and reproduction commands:
[SHARED-TABLE-PROFILE-ACCEPTANCE](../../handoffs/SHARED-TABLE-PROFILE-ACCEPTANCE.md).

Physical Android/iOS, phone LAN/CORS/GPS/video/performance and human review remain
pending. Browser transport is real FastAPI over stdio, separate from TCP smoke.
Owner scope checks fail on the existing mixed branch against origin/main; isolate
the task patch and obtain affected-owner review before integration. No PR was
submitted and no commit, push, merge or deployment was performed.
