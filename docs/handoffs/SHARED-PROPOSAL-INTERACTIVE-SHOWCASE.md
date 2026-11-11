# SHARED-PROPOSAL-INTERACTIVE-SHOWCASE Handoff — ten real app actions

**Owner:** Direct leader proposal/media assignment (shared)  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no invented Issue or submitted PR  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Owner scope / base:** Local `artifacts/proposal-showcase-interactive/`, the
repository continuation guide and this handoff. Existing mixed workspace retained.
**Shared changes and approval:** User explicitly requested HyperFrames/GSAP/
ppt-master, approved ten showcase pages (two per tab), extended to 25–30 seconds,
and selected the first 28 seconds of the uploaded remix. Native-edit confirmation
required by ppt-master was obtained before editing. No contract change.

## Summary

New 35-slide editable deck replaces five old showcase pages with ten actual
before/after app actions. Discover opens/applies filters; Planner optimizes/saves
a plan; Social selects Community/publishes; Together creates a reciprocal-Like
match/opens its conversation; Profile crops/saves an avatar. Cursor, press ring,
result reveal and SFX run automatically on slides 4–13, then slide 14 waits.
Opening 28-second music has 0.4-second fade-in and 0.7-second fade-out.

HyperFrames/GSAP supplies an independently editable, seekable camera/cursor
preview. Native PowerPoint supplies editable image objects, text/cursor geometry
and seven animations per showcase slide. These are replays of captured real
interactions, not a live network backend embedded in the presentation.

The previous clarified timeline is retained and renumbered to 29–33. It separates
core delivery, integration/stabilization before 24 Nov, feedback/freeze/rehearsal
before 27 Dec, with individual outputs and proposed mentor windows. Native team
content and eight-letter ending are retained. All 35 notes, bilingual combined
Word/PDF and three individual scripts match; 554 spoken English words, 300-second
planned budget. Static PDF has 34 pages, excluding the off-canvas logo setup.

## Changed files

- `artifacts/proposal-showcase-interactive/` (ignored) — new PPTX/PDF, HyperFrames
  source/assets, audio plan/mix, 20 fresh captures, scripts, checks, portable ZIP,
  README/CONTINUE and preparation guide. Original deck/music/full film untouched.
- `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md` — latest revision and operation entry.
- This handoff — actual evidence, limitations and prepared PR description.

## API / schema / shared-contract impact

None. No app, schema, saved database, credentials, API, navigation, design-token
or project build configuration changes. Real UI capture used existing compiled
Expo output and the in-process transport with real FastAPI TestClient against a
disposable migrated database/media directory. Synthetic adults opted in; both
Likes occurred before the demonstrated match. Demo photos are existing food assets.

## Actual tests and results

- `capture_app.mjs`: ten real UI actions, 20 paired captures, no browser errors;
  actual API success evidence in captures/manifest.json. This is in-process
  integration evidence, not TCP/CORS or device validation.
- HyperFrames 0.8.220 check: passed, zero errors/warnings in lint, runtime, layout,
  contrast, craft and audio. Optional numerical motion audit was disabled.
  Inspected all ten beat pairs, phone sheets, all nine seams and focused clicks.
- Unmodified ppt-master round-trip export: passed SVG capacity/export validation.
  Final delivery check: ZIP/relationships passed, 35 slides/notes, no external
  media; font portability advisory remains. Fonts/licenses are supplied.
- Exporter direct rebuilt-slide audio produced a relationship-ID readback
  mismatch. Diagnostics retained; no skill/validator modified or disabled.
  Official export without that sound field passed. finish_native.py then used
  the skill's unmodified shared transition core and validator to attach the mix.
- Desktop PowerPoint 16.0 actual Slide Show: entered 4–14 in order, reached 14
  after about 28.3 seconds, held there. Native timings calibrated for measured
  overhead. Ten result-state PNGs and static PDF exported in PowerPoint.
- `verify_delivery.py`: passed music source hash/start/duration, embedded mix
  bytes/no clipping, ten auto pages, native animations/logo, 35 notes and matching
  EN/VI Word/PDF passages, individual scripts and 300-second budget. Original deck
  matches the imported snapshot. Sound was measured, not heard.
- `package_delivery.py`: ZIP CRC and payload SHA-256 checks; portable source,
  fonts/notices and instructions included. Excludes tools/env/cache/full MP3.
- Scope `--owner together --base origin/main`: failed on existing mixed workspace
  (4,506 changed paths before this handoff); exact report scope.txt. First run
  hit console encoding; repeated with Python UTF-8 and obtained complete report.
  No exemptions, ownership changes or misleading base used.
- Full app Python/TS regressions, mobile devices, TCP/CORS, remote Meet audio,
  alternate-machine playback and full live five-minute rehearsal: **not run**.
  No standalone showcase MP4 or existing full-film render performed.

## Known problems / incomplete criteria

PowerPoint timing depends on the presentation machine; observed playback is
about 28.3 seconds versus exact 28-second GSAP/audio. Rehearse with system audio
shared to the actual listener. Fonts are supplied, not embedded. Profile uses a
food image as a safe synthetic avatar. The full five-minute live timing is a
target, not a measured presenter run. No unresolved structural delivery failure.

## Integration notes and next agent instructions

Open the new PPTX with timings enabled. Click after 3, resume speaking on 14.
Local preview http://localhost:3032/#project/hyperframes; artifact README explains
restart. Preserve later PowerPoint edits before regeneration; read CONTINUE.md
and REVIEW.md. Do not overwrite the historical 30-slide deck or original film.
Artifacts are ignored; preserve/copy the ZIP separately during machine transfer.

## Security/privacy notes

All work remains local. No real saved DB/media/credentials imported into the
capture fixture, no public upload, paid service or message sent. Supplied team
portraits/contacts remain in the private proposal. No commit/push/merge performed.

## Prepared PR description (not submitted)

Title: Expand proposal showcase to ten app interactions with opening music

Replace the five-state showcase with two real before/after interactions for each
tab. Add cursor/click/result animation and SFX synchronized to the opening
28 seconds of the supplied remix, then return to manual speech. Supply editable
HyperFrames/GSAP source and native PowerPoint, preserve the clarified timeline,
and synchronize notes, rehearsal scripts and static fallback to 35 slides.

Validation: HyperFrames checks/visual review, ppt-master delivery/readback,
PowerPoint timed playback, script/notes/audio consistency and ZIP integrity.
Remote listening and live rehearsal remain human checks. Scope gate reports
the existing mixed workspace; isolate only authorized presentation files for PR.
