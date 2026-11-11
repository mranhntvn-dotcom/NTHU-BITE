# SHARED-PROPOSAL-SHOWCASE-TIMELINE — music and delivery stages

**Owner:** Direct leader proposal/media assignment (shared)  
**AI agent:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no invented Issue or submitted PR  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Scope / base:** Local `artifacts/proposal-presentation/`, its repository guide
and this handoff. Existing mixed workspace preserved; no branch switch.
Prior context: SHARED-PROPOSAL-PRESENTATION-MORPH and existing script revision.

**Authorization:** The user requested continuing the presentation, embedding the
uploaded 3 Strikes music in an automatic 15–20-second showcase, delegated the
choice of a clear beat segment, and requested a clearer timeline. No app policy,
public publication or full-film render is included.

## Result and changed files

Main PPTX embeds an excerpt from the supplied Yazhe remix MP3, source
91.393741–108.539741 seconds, 17.146 seconds total, estimated 139.975 BPM.
Five eight-beat states run on slides 4–8; slide 9 stops music and waits for speech.
Short Morph transitions and timer compensation were checked in desktop PowerPoint.
The Manual deck remains silent and waits for every click. Original MP3 unchanged.

Timeline slides explain three stages with individual outputs: core flows by
14 Nov; integrate by 17 Nov, stabilize from 18 Nov and pitch 24 Nov; feedback
improvements, proposed freeze 13 Dec, test/rehearse and final 27 Dec. Mentor windows
remain proposed. User-edited roles: Zhang Food/Planner; Lee Social/data coordination;
Ruan Profile/Together; all three collect data. Repository ownership is unchanged.

Native geometry, portraits, frozen UI captures and eight editable logo letters
remain. Notes/scripts match: 554 English words and a 300-second planned budget.
Ignored artifacts include both PPTX files, 29-page slide PDF, combined/individual
scripts, combined script PDF, ZIP/checksums, audio/timing, update/QA/export scripts,
focused snapshots, README/CONTINUE and the timeline preparation guide.
`docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md` is the current repository entry.

Backups: `backups/before-showcase-music-*`. Preserve later native edits before
`sync_presentation.py`. Older initial-generation/revision scripts predate music.

## API / schema / shared-contract impact

None. No app/API/schema/DB, film-source, original portrait, auth, navigation or
project build-config edits. Presentation assignments do not change owner policy.

## Actual checks

- `check_showcase.ps1`: PowerPoint 16.0 recognizes native Morph and embedded sound.
  Actual Slide Show enters 4,5,6,7,8,9 in order and holds on 9. Entry-to-entry time
  17.023 seconds; maximum grid deviation 0.123 seconds. Final focused text bounds:
  no overflow. Earlier harness failures were fixed; current evidence is in
  `reports/showcase-powerpoint.json`. Frame-perfect portability is not claimed.
- PowerPoint exports the updated 29-slide PDF and focused PNGs; timeline/mentor
  snapshots visually inspected. Edge exports the combined DOCX and preparation
  guide to the rehearsal PDF.
- `verify_deck.py`: validates both 30-slide/30-note decks, 29 Morph transitions,
  controls, embedded WAV bytes/duration and stop action, timeline text, matching
  EN/VI Word/PDF passages, playback sequence/grid and no overflow.
- `package_delivery.py`: ZIP integrity and payload hashes; fonts/notices, audio
  excerpt/timing and instructions included.
- Scope: `--owner together --base origin/main` returns 1 on the existing mixed
  workspace (4,504 changed paths at this check). No exemptions/base manipulation.
  Exact output: `reports/scope-showcase.txt`.
- App Python/API, TS lint/typecheck and native app tests: **not run**, no app change.
  Live five-minute delivery, remote Google Meet audio and alternate-machine
  playback/fonts: **not run**.

## Follow-up and security

Rehearse on the actual computer with timings enabled and audio heard remotely.
Timing varies with machine load. Install the included fonts; they are supplied,
not embedded. Keep speaker notes private. Main deck works offline; Meet needs
a network. PDF/Manual fallbacks are silent. Five minutes remains a target.

Artifacts are ignored: preserve the folder/ZIP during transfer and isolate task
files before a PR. No push, merge, submission, public upload or paid service.
Supplied portraits/contacts remain local; no messages sent or app data imported.

## Prepared PR description (not submitted)

Title: Embed proposal showcase music and clarify the delivery timeline

Embed the supplied 3 Strikes excerpt and advance five product states on its beat,
then return to manual narration. Rewrite the timeline into core delivery,
integration/pitch and final preparation with individual outputs and proposed
mentor windows. Synchronize scripts, static fallback and portable package.

Validation: PowerPoint playback/static exports, bilingual file/notes checks,
beat-grid tolerance and ZIP integrity passed. Remote audio and live rehearsal
remain human checks. Scope gate reports the existing mixed workspace; no app edits.
