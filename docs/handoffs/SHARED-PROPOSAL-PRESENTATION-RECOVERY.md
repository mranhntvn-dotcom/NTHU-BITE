# SHARED-PROPOSAL-PRESENTATION-RECOVERY Handoff

> Superseded identification: this recovery checked only the historical 30-slide
> deck. The user corrected the active target to the newer 35-slide revision in
> `artifacts/proposal-showcase-interactive/`. Use
> `SHARED-PROPOSAL-INTERACTIVE-SHOWCASE.md` and that project's `qa.json` for the
> current presentation. This report does not certify completion of that revision.

**Owner:** Direct leader assignment, shared proposal assets  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct task, no invented Issue or submitted PR  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Owner scope / base commit:** Local presentation deliverables and this handoff;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`. Existing mixed work preserved.
**Shared changes and approval:** User requested checking progress and finishing
the presentation after accidentally closing Codex. Prior approved work is recorded
in `SHARED-PROPOSAL-SHOWCASE-TIMELINE.md` and
`SHARED-PROPOSAL-PRESENTATION-SCRIPT-REVISION.md`.

## Summary

Recovery confirmed that the previous session had already saved all presentation
deliverables and the portable archive. No missing slides, mismatched scripts or
stale archived deliverables were found. Final verification and visual review are
complete; no new slide-content edit or rebuild was necessary.

The main deck contains 30 editable slides, 30 notes and a 17.146-second embedded
music showcase. Slides 4–8 advance automatically; slide 9 stops music and waits.
The silent Manual variant, 29-page static slide PDF, combined bilingual script,
three individual speaker scripts and portable ZIP are ready locally. Timeline
and mentor-review revisions match the saved allocation: Zhang Food/Planner,
Li Social/data coordination, Ruan Profile/Together; all three collect data.

## Changed files

- `artifacts/proposal-presentation/reports/qa.json` — rerun validation results.
- `artifacts/proposal-presentation/reports/recovery.json` — archive integrity,
  current-file hashes and final recovery status.
- `artifacts/proposal-presentation/reports/scope-recovery.txt` — actual scope output.
- `artifacts/proposal-presentation/review/recovery/final-slides-*.jpg` — contact
  sheets rendered from the current final PDF, all 29 pages visually inspected.
- This handoff — recovered status and precise remaining human checks.

Decks, scripts, fonts, archive and user edits were preserved without rebuilding.

## API / schema / shared-contract impact

None. No app, database, dependency, authentication, navigation or ownership change.

## Actual tests and results

- Isolated Windows Python `scripts/verify_deck.py` — passed: both 30-slide decks,
  30 notes each, 29 Morph transitions with Fade fallbacks, intended automatic/manual
  controls, local embedded audio, valid native finale, matching English/Vietnamese
  passages across notes/Word/PDF, 29-page static PDF and 19-page script PDF.
- ZIP CRC and all embedded `SHA256SUMS.txt` entries — passed. Every packaged file
  matches its current local counterpart, including Fonts/Team/Audio mappings.
- All 29 final slide PDF pages — rendered locally and visually inspected; no
  missing content, clipped planning text or broken member portraits observed.
- Prior desktop PowerPoint playback report remains valid evidence for the
  unchanged deck: showcase 4→5→6→7→8→9, holds on 9; 17.023 seconds measured,
  maximum beat-grid drift 0.123 seconds. Playback was **not rerun in recovery**.
- `python -X utf8 scripts/check_scope.py --owner together --base origin/main` —
  **failed**, existing mixed/shared workspace; full output in scope-recovery.txt.
  No exemption, reclassification, branch switch or alternate diff base used.
- Live team delivery, Google Meet remote audio, alternate-machine fonts/playback
  — **not run**. App Python/API, TS and native tests — **not run**, no app changes.

## Known problems / incomplete criteria

Five minutes is a planned budget, not a measured live delivery. Mentor windows
and the 13 December freeze are proposed targets. Install included fonts and
rehearse remote audio on the actual Google Meet setup. No remaining local
slide-authoring defect was found during recovery.

## Integration notes and next agent instructions

Open `artifacts/proposal-presentation/NTHU-BITE-Proposal-Morph.pptx` in desktop
PowerPoint with timings enabled. Click once after slide 3; resume speaking on 9.
Use `NTHU-BITE-Presentation-Package.zip` for transfer. The artifact folder is
ignored by Git, so repository documentation alone cannot restore it. Read the
project README/CONTINUE before further edits; preserve manual edits and avoid
the older full-deck generator. Isolate task paths before preparing an actual PR.

## Security/privacy notes

Review used existing local presentation assets only. Supplied portraits/contacts
remain local. No app database, credentials, external message, publication, push
or merge was involved.

## Prepared PR description — not submitted

Title: Record recovered proposal presentation delivery and final validation

Confirm the saved editable proposal deck, revised timeline/mentor slides and
three-person scripts after an interrupted Codex session. Validate the current
portable archive and visually review every static slide without rebuilding over
manual edits. File and archive checks pass; live Meet audio and timed team rehearsal
remain human checks. The mixed branch still fails the owner scope gate.
