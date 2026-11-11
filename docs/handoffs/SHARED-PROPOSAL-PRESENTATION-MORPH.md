# SHARED-PROPOSAL-PRESENTATION-MORPH Handoff — live presentation backup

**Owner:** Direct leader media assignment (shared proposal assets)  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no invented Issue, no PR submitted  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Owner scope / base commit:** Presentation artifacts, dedicated guides/handoff and
the explicitly requested team portrait/contact update in the full film;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`. Existing mixed workspace preserved.

**Shared changes and approval links:** Direct conversation requested a PowerPoint
with Morph and a three-speaker script. Later messages explicitly clarified
阮進英 = Ruan Jin Ying and supplied three named portraits plus Zhang/Lee emails.
No app ownership/contracts or public upload was authorized/inferred.

## Summary (human-readable)

Created a live five-minute backup from the approved film, preserving its story,
product-ad showcase, MVP-before-extras, team/assignments, weekly individual tasks,
mentor objectives and native-letter outro. Both 30-slide PowerPoints use editable
native text/shapes, image crop/mask geometry and actual Morph extension markup.
Main deck automates only the silent showcase and outro setup; the Manual variant
waits for clicks throughout. A 29-page static PDF skips the off-canvas logo setup.

Prepared 586 English words for three speakers, Vietnamese rehearsal translations,
30 Presenter Notes and combined/individual Word scripts. Stage budgets are
117/96/87 seconds; Ruan's includes 21 silent seconds, leaving roughly balanced
spoken allocations. Timings are planned; no live rehearsal is claimed.

All portraits/emails are now present in both PowerPoint and the HyperFrames member
scene. Ruan Jin Ying remains displayed Leader. Root portrait files were not altered;
copied JPEG metadata was removed while preserving compressed pixel data. Native
viewport crops frame faces. The Lee image uses actual 2480×3307 source coordinates.

## Changed files

- `artifacts/proposal-presentation/` — two PPTX files, static PDF, combined script
  DOCX/PDF/MD/HTML, three individual scripts, portable ZIP, local assets/fonts with
  notices, source generators, timing/content data and actual QA/static-review reports.
- `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md` — durable continuation entry; project
  `README.md` / `CONTINUE.md` contain operating modes and design/edit constraints.
- Film `team.json`, `compositions/members.html`, `assets/avatars/`,
  `scripts/build_film.py` — narrow member update and support for the same crops in
  future authoring. The whole film was not regenerated.
- Film `DESIGN_LANGUAGE.md`, `CONTINUE.md`, `README.md`, `REVIEW.md` and reports —
  member inputs resolved and current validation. Initial pending-member notes in
  earlier review sections/handoffs are historical.
- `docs/proposal/PROPOSAL-FILM-EDITING-GUIDE.md` — link to this separate backup presentation.
- This handoff. No app/API/schema file was edited.

Artifacts are locally ignored; preserve the local folder/ZIP during transfers.
Repository documentation alone does not contain the media. Do not bulk-stage the
mixed workspace, root portraits or unrelated changes.

## API / schema / shared-contract impact

None. No DB changes/migrations, app dependencies, privacy-policy changes, auth,
navigation or product-token edits. Media tooling uses an isolated artifact `.venv`.
No real portrait was imported into app accounts and no user message/email was sent.

## Actual tests and results

- `scripts/verify_deck.py` — passed: 30 slides/notes per PPTX, 29 Morph extensions
  and Fade fallbacks, 169 matched object-name pairs, unique names, correct auto
  slides `[4,5,6,7,8,29]` versus none in Manual, native eight-letter finale, three
  member photos/all contacts, valid crop/bounds, no external media/macros or video.
  Exact English/Vietnamese passages match combined and individual Word files.
- LibreOffice static export — succeeded: 29-page slide PDF and 13-page combined
  script PDF. All 30 slide states inspected through contact sheets; final member
  frame and representative script pages also inspected. Font resources included
  with notices, not embedded in PPTX.
- HyperFrames `check --json` after member update — passed with two existing
  deliberate repeated-image warnings; no runtime/layout/audio errors. Focused
  member snapshots inspected after correcting the Lee crop to source resolution.
- Film `scripts/qa_project.py` — passed: existing 300-second source/audio contract
  preserved, all runtime assets local, no full-film MP4. No voice regeneration.
- Preview kept running at `http://127.0.0.1:3025/#project/full-film`, HTTP 200.
- Scope checker against `origin/main` — fails on the existing mixed/shared
  workspace; exact output/count in presentation `reports/scope.json`. No exemption,
  ownership reclassification or base manipulation was used.
- Microsoft PowerPoint animation playback, slideshow-controller behavior, live
  timed rehearsal and alternate-machine font rendering — **not run** (PowerPoint
  unavailable on this Linux host). XML/static checks are not those checks.
- App Python/API tests, TS lint/typecheck/native app checks — **not run**, no app
  changes. No paid generation, public upload, full-film MP4, push or merge.

## Known problems / incomplete criteria

- Actual Morph interpolation must be reviewed in PowerPoint. Install the included
  fonts on the presentation computer; PDF is the reviewed static fallback.
- Five minutes is a rehearsal budget, not a measured live result. Do not read both
  languages or every weekly table cell aloud.
- Accounts/Together build credits remain unconfirmed, separate from speaking roles.
  Weekly tasks/mentor objectives are proposed; official meeting dates/evidence open.
- Full film music remains its labelled original temp. A root MP3 titled 3 Strikes
  Remix was discovered during this task; it was not silently substituted/retimed
  or represented as the original Terror Jr recording. The live deck has no audio.
- Dense screenshot text benefits from landscape/full-screen projection. Benefit
  headings and complete control groups provide the main read.

## Integration notes and next agent instructions

Open `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md`, then project README/CONTINUE and current
QA. Source `scripts/content.py` controls scripts/cues/time. Native PowerPoint edits
are supported; do not rebuild over them without preserving/reviewing a copy.

Current member source is the film `team.json`; both projects contain frozen local
portraits. Ruan Jin Ying is the Leader, email `monsieur.anhntvn@gmail.com`;
張明智 uses `tritruongminh.vn@gmail.com`; 李仲哲 uses
`ben.dash.0119.88@gmail.com`. Portrait mappings were explicitly supplied by user.
Keep HyperFrames history/catch-up before future film edits. Full MP4 remains deferred
until later explicit approval. No submission/upload or repository integration here.

## Security/privacy notes

User-authorized personal portraits/contact details appear only in local proposal
media; no app data/import, web publication or external message. Copied image metadata
was stripped; original uploads preserved. Deck media is embedded and local; no
credentials, API secrets, macros or external runtime resources. Font licenses travel
with the package. Do not publish these portraits/contacts without a later instruction.

## Prepared PR description (not submitted)

Title: Add Morph presentation backup and three-person proposal scripts

Adapt the approved NTHU BITE promo into native editable PowerPoint slides, with
automatic showcase/manual controls, a static PDF and bilingual three-speaker notes.
Apply the supplied member portraits/emails to both the deck and film member scene;
preserve Ruan Jin Ying's confirmed Leader identity and the approved design rules.

Validation: file/notes/crop/timing QA passed, static exports visually inspected,
HyperFrames member checks passed with existing image-reuse warnings. PowerPoint
playback and live rehearsal remain human checks. Scope gate reports the existing
mixed workspace; isolate this task before any real PR. No app/API/schema changes.
