# Pull Request — SHARED-CLUB

- **Issue:** Direct assignment; no supplied GitHub Issue
- **Branch:** `feature/accounts-together-reform` (mixed workspace; isolate task changes)
- **Feature owner:** Coordinated Food, Social, Together and shared integration
- **Impact:** High; implementation authorized by the direct request and existing Club contract

## What changed and why

Complete the existing local Club flows: catalog-backed Bibi search, explicit meal
journal, CP/levels/badges, opt-in faculty/campus rankings, private canteen heatmap,
and capacity-safe Table parties with canonical member chat. Keep saved plans
separate from meals eaten, and preserve existing dating, Social audiences and data.
Refresh all five tabs with white/ink, cobalt/yellow and native accessible controls.
Photobooth previews fresh captures and publishes one frame after explicit consent.

Fix integration defects exposed by tests/review: schema0014 health/import support,
party capacity bypass through generic groups, automatic host-departure cleanup,
invalid Bibi constraint relaxation and ambiguous photo retry audience mismatch.
Remove fabricated calorie targets and show unknown nutrition honestly.

## Acceptance / demonstration

- [x] Two accounts use the rendered app with real disposable FastAPI/SQLite.
- [x] Bibi returns only catalog dishes and labels local/provider results.
- [x] Actual meal/spend logging stays private and separate from saved plans.
- [x] Real CP, opt-in ranks and private heatmap appear in Profile.
- [x] Create/join/self-check-in/chat/cancel Table; dating remains reachable.
- [x] Fresh-camera preview/crop and deliberate private photo publication.
- [x] Five tabs render at320/390/768/1280; keyboard tab selection exposed.
- [ ] Four-frame composite export, QR aid and physical native acceptance.

## Tests actually run

- Full backend284 passed; Ruff check passed.
- Script suite28 passed,3 skipped (Windows PowerShell unavailable).
- Client63 passed; TypeScript and ESLint passed; Expo web export passed.
- Real HTTP startup/auth/catalog/planner/profile smoke passed on disposable SQLite.
- Rendered Club browser smoke passed all seven gates, fake camera and20 responsive
  tab captures; no page errors or unexpected transport failures.
- Synthetic0012/0013→0014 preservation, backup and no-op checks passed.
- Scope checks failed for the preexisting mixed branch/coordinated shared work;
  no ownership-policy or diff-base exemptions. Branch whitespace also includes
  preexisting skill/CRLF problems. See handoff for task-file checks and logs.

## Contract and data changes

- [x] Additive API/schema/OpenAPI documented; existing APIs retained.
- [x] Forward-only migrations0013/0014 synthetic-tested; saved DB not migrated.
- [x] Shared visual/navigation labels updated; route names unchanged.
- [ ] Affected-owner human integration review and selected baseline still required.

No new runtime dependency, external message, real provider call, push, merge,
public deployment or saved private-data reset. Leaderboard defaults off; canonical
privacy/blocks/restrictions apply. Attendance is self-confirmed, not GPS proof.

## Handoff / reviewer notes

[Detailed handoff](../../handoffs/SHARED-CLUB.md) lists files, actual commands, screenshots,
security and incomplete criteria. Local browser evidence lives in
`.cache/club-implementation/browser/`; final `results.json` is authoritative,
initial failed-run evidence remains retained. Real campus data, provider billing,
SSO/push/widgets, large native text/screen readers and TA grading metric are open.
Review these task changes independently of unrelated dirty files. No PR has been
submitted and no human review/merge is claimed.
