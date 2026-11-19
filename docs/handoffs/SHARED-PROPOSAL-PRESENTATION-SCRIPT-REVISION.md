# SHARED-PROPOSAL-PRESENTATION-SCRIPT-REVISION Handoff

**Owner:** Direct leader assignment, shared proposal presentation assets  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct task, no invented Issue or submitted PR  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Owner scope / base commit:** Presentation artifacts and dedicated continuation
documentation; HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`. Preserve the mixed
workspace and the user's manual PowerPoint edits.

**Shared changes and approval:** The user requested updating the script to match
their member/assignment edits and making the timeline and mentor check-ins
understandable. They previously clarified that delivery is live over Google Meet.
This is a proposal-content task; it does not amend repository feature ownership.

## Summary

Updated the slide-by-slide English/Vietnamese rehearsal script, combined and
individual Word/Markdown copies, HTML/PDF, timing manifest and presenter notes.
The spoken script is 554 English words. Its five-minute clock is a rehearsal
budget, not a measured team performance.

The user's presentation allocation is Zhang: Discover/Planner; Li: Social + Data
Collector; Ruan: Profile + Together. Everyone collects campus food data; the plan
describes Li coordinating collection. Accounts ownership is not silently assigned.
All known portraits/contact details remain local and unchanged by this task.

Timeline slides now describe three stages: working flows by 14 Nov; integration
by 17 Nov and stabilization from 18 Nov for the confirmed 24 Nov pitch; selected
feedback fixes before a proposed 13 Dec feature freeze, then tests/rehearsal for
the confirmed 27 Dec final. Rows describe demonstrable outputs rather than only
feature names, and do not claim those outputs are complete today.

Mentor #2 is proposed before the MVP pitch (8–17 Nov); #3 after the pitch and
before freeze (25 Nov–12 Dec). Neither window is an official course appointment.
Each agenda identifies evidence to bring, questions to ask and decisions to leave
with. The guide explains “feature freeze” and separates private preparation from
the short spoken passages.

## Changed files

- `artifacts/proposal-presentation/scripts/content.py` — corrected spoken roles,
  specific timeline/check-in passages and milestone rows. A concurrent showcase
  edit later supplied the current audio-based timing calculation.
- `scripts/revise_existing_deck.py` in that artifact directory — narrow text/notes
  revision and script export; preserves unrelated package parts and existing music.
- `scripts/build_speaker_docs.py` — synchronized combined/individual Word scripts,
  Google Meet cues and a preparation appendix in the combined document.
- `scripts/export_script_pdf.ps1`, `scripts/export_office.ps1` — local rendering;
  script PDF can be exported independently while another session uses PowerPoint.
- `scripts/verify_deck.py`, `requirements-media.txt`, `scripts/package_delivery.py`
  — actual script/PDF validation, isolated media-only pypdf dependency, guide
  included in the portable package. App dependencies are unchanged.
- Combined/individual scripts, `slides.json`, current PPTX variants/static PDF,
  `TIMELINE-AND-MENTOR-GUIDE.md`, artifact README/CONTINUE and validation reports.
- `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md` and this handoff — continuation instructions.

Artifacts are locally ignored. Their files and ZIP must be preserved separately
when transferring the project; repository docs alone do not contain them.

## Concurrent changes and preservation

The initial current deck and deliverables were backed up under
`artifacts/proposal-presentation/backups/before-script-revision-20261031-073243/`.
Initial narrow revision preserved member slide 22 byte for byte and every
assignment object except its obsolete pending-Together footer; see
`reports/script-revision-preservation.json` for that operation's evidence.

During this task, another session added the local 17.146-second 3 Strikes excerpt,
beat-based transitions, name/layout adjustments and a playback-check helper. The
user was asked about simultaneous editing; absent a response, this task preserved
those existing changes. Audio selection/authoring was not performed by this
script task. The final main deck contains that audio; Manual is silent.

A later attempt to apply another narrow deck pass was rejected by the Windows
file lock while the other session used PowerPoint. No force-unlock or overwrite
was used. Script generation and PDF rendering were completed independently.
Current deck notes and final scripts have matching English/Vietnamese passages.
Preservation reports describe their recorded operation, not every concurrent
change since the original backup. Do not run the old full `build_deck.py` over
the edited presentation; it contains older roles/layout.

## API / schema / shared-contract impact

None. No app code, runtime dependency, database, migration, navigation, privacy
policy, authentication or repository ownership policy was changed for this task.

## Actual checks and results

- `scripts/verify_deck.py` under the isolated `.venv-windows` — passed on the final
  current deliverables: both 30-slide/30-note PPTX variants; 29 Morph extensions
  with Fade fallback; correct main/manual controls; native-letter finale; local
  media; script passages match notes, all four Word documents and the script PDF
  in both languages; 29-page static PDF; 20-page combined script PDF; 300-second
  contiguous target clock and 554 spoken English words.
- `scripts/export_script_pdf.ps1` — passed; fresh PDF from the updated local HTML,
  checked by content extraction rather than merely checking that a file exists.
- PowerPoint static PNG exports of slides 24–28 visually inspected. The current
  separate `reports/showcase-powerpoint.json` also records timed showcase playback,
  a hold on slide 9 and no text overflow. That playback report was produced by the
  concurrent showcase work; it is not a three-person Google Meet rehearsal.
- The first generic QA run rejected a negative member-photo crop. The checker
  was corrected to permit native source-rectangle outsets while checking positive
  rectangle dimensions; no portrait was cropped again. See Microsoft's
  [SourceRectangle documentation](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.drawing.sourcerectangle).
- Word COM PDF export stalled. Only the task-created hidden Word process was
  stopped; source DOCX remained unchanged. Edge produced the validated script PDF.
  A later Office export collided with the concurrent PowerPoint session; standalone
  script PDF export avoids that dependency.
- `python -X utf8 scripts/check_scope.py --owner social --base origin/main` —
  **failed**, as expected for the existing mixed/shared workspace. Output:
  `reports/scope-script-revision.txt`. The initial non-UTF8 invocation also failed
  to print a Vietnamese filename; the UTF8 rerun produced the full scope result.
  No policy exemption, file reclassification or misleading base was used.
- Google Meet sharing/audio, live team pacing and alternate-machine fonts —
  **not run**. App Python/API tests, TS checks and native app tests — **not run**;
  no app change. No upload, external message, push, merge or film MP4 export.

## Known problems / human follow-up

- Confirm official mentor dates and review the proposed intermediate delivery
  targets as a team. Capture actual feedback after each meeting.
- Rehearse one full Google Meet run using the intended computer, one operator,
  microphone handoffs and the main deck's audio. Choose Manual/PDF if needed.
- The 13 Dec freeze and five-minute timing remain targets; do not present them
  as evidence of completed work or measured performance.
- Coordinate further edits with the other active presentation session. Do not
  force-replace a deck while PowerPoint holds it open.
- Isolate this task's paths before a real PR; the repository-wide scope gate
  cannot certify the mixed branch as one owner's task.

## Security/privacy notes

No app database/private user media was accessed. Existing user-supplied portraits
and contacts remain in local presentation assets. No external publication or
messages. Media dependencies and browser printing use isolated artifact folders;
application dependencies and credentials were not changed.

## Prepared PR description — not submitted

Title: Align proposal scripts with edited team roles and clarify delivery milestones

Update the three-person proposal scripts and presenter notes to match the user's
edited Discover/Planner, Social/data and Profile/Together allocation. Replace vague
weekly labels with staged outputs around the 24 Nov pitch and 27 Dec final; give
each proposed mentor review a demonstration, questions and explicit next actions.
Keep detailed preparation separate from the 554-word spoken script.

Validation: current scripts match all 30 notes and combined/individual Word/PDF
copies; PPTX structure and static PDF checks pass. Existing concurrent showcase
edits are preserved. Google Meet rehearsal remains a human check. The scope gate
fails on the pre-existing mixed branch; no app/API/schema changes or merge.
