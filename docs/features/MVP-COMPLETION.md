# MVP-COMPLETION implementation contract

**Later requirements:** [UI-REFRESH.md](UI-REFRESH.md), dated 2026-10-11, updates
the target visual layouts and adds Profile avatar and daily planned nutrition.
This handoff-era contract describes the prior implemented slice; its test results
do not establish completion of the new requirements. White-first guidance now
supersedes warm-white guidance; private visibility and Together rules remain.

Direct project-leader assignment, 2026-10-10. Existing feature branch preserved.
Shared API/schema/UI work authorized by this assignment; architecture unchanged.

- Phase 0: untrack exposed local credentials; rotate only the verified dedicated
  demo account; revoke only its sessions. Never rewrite history or destroy DBs.
- Demo catalog explicitly synthetic, [DEMO]-prefixed and separate from verified
  data. Explicit import only, no unverified campus claims or nutrition.
- Design: warm white, dark readable text and pastel green/coral/purple surfaces;
  accessible shared components, real tab icons, platform typography. Token values
  are implementation choices under Phase 2 authorization, not a new identity.
- Social: own private posts only until broader visibility/moderation is approved.
  JPEG/PNG decoded/re-encoded with size/pixel limits, generated private filenames,
  authenticated media access; create/list-own/feed/delete-own. Feed is private.
- Together: approved two-party confirmation/manual label and streak core only.
  Lifecycle, GPS thresholds and recovery semantics requested separately; no
  unapproved policy is enabled. No raw coordinates shared or retained.
- Memories: participant-viewable, append-only photo/caption contributions to
  completed sessions. Shared editing/deletion remains unavailable while OPEN.
- All identity and event times come from server auth/clock, not client claims.

Validation: existing gates plus real HTTP smoke, migration preservation,
private-media authorization, duplicate/concurrent Together requests, Taiwan-day
and streak boundaries, rendered web workflows where tooling is available.
Native/GPS/release performance require device evidence; report separately.


## Saved follow-up approval and resume state

Root DECISIONS.md already records approved lifecycle/GPS/recovery follow-up answers:
both confirm; no expiry; either can cancel before completion; one active pair;
GPS <=100m apart, <=50m accuracy, <=120s server-receipt freshness; manual explicitly
declared; two successful recoveries per pair/Taiwan month, 48h grace after 72h,
credit adds one and only credited events move continuity. These supersede the
earlier requested-separately wording above. Broad Social/memory-edit policies
remain OPEN. Raw GPS is not persisted; only bounded transient receipts support
comparison, with 120s validity and periodic cleanup.

MVP-COMPLETION implementation gates passed; expanded MVP-WEB gate remains
unverified due sandbox request denial. Native GPS adapter/device/release criteria
are outstanding. Read VERIFICATION.md and both checkpoint journals before resume.
