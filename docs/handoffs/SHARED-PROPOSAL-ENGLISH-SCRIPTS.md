# SHARED-PROPOSAL-ENGLISH-SCRIPTS Handoff - per-person speaking files

**Owner:** Direct user presentation/documentation assignment (shared)  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct task,
no invented Issue, no submitted PR  
**Date:** 2026-10-31  
**Status:** Ready for Review

**Owner scope / base commit:** New `docs/proposal/speaking/` documents, a focused
entry link in `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md`, and this handoff. HEAD was
`46b1f797614ab04d966f4d207de28013ec5ea970`. Mixed pre-existing work was retained;
no switch, pull, stash, reset or broad staging was performed.

**Shared changes and approval:** The user directly requested easy-to-read
English speaking scripts following the proposal PowerPoint, one file per person,
plus a way to present, change slides and read privately on Google Meet. This
authorizes these documentation outputs. No shared runtime contract is changed.

## Summary

Provide separate editable Word and readable PDF files for Ruan Jin Ying,
Zhang Ming Zhi and Lee Zhong Zhe. Each PDF has three pages; all return turns,
handoffs, slide numbers and automatic silent sections are included. The spoken
script has 478 words, distributed 155 / 170 / 153. The estimated total at 120
words per minute is 4:48, including a showcase/logo/pause allowance. This is a
planning calculation, not a measured live rehearsal.

Read the actual 35-slide PowerPoint XML. Correct the old narration's 12:10 /
1:00 to the deck's 12:15 / 1:20, and use the final slide's actual tagline.
Preserve the earlier speaking roster, including Lee presenting Profile while
the proposal development assignment lists Ruan for Profile/Together. Do not
reinterpret these roles as repository ownership changes. Keep extensions and
intermediate timeline targets explicitly proposed, and mentor dates unconfirmed.

The Google Meet guide recommends one operator with private scripts, explains
one-screen windowed PowerPoint, a phone alternative and two-monitor use, and
cites current Google/Microsoft help for sharing, audio and presentation controls.
An operator cue sheet supplies the last words and next speaker for each slide.

## Changed files

- `docs/proposal/speaking/01-Ruan-Jin-Ying.*`, `02-Zhang-Ming-Zhi.*`,
  `03-Lee-Zhong-Zhe.*` - separate DOCX/PDF and matching local HTML/Markdown.
- `docs/proposal/speaking/script.json` - reviewed English speech and cues.
- `docs/proposal/speaking/build_documents.py`, `print_pdfs.cjs` - local document
  generation; standard-library Python and existing Playwright/Edge.
- `docs/proposal/speaking/README.md`, `GOOGLE-MEET-GUIDE.md`, `OPERATOR-CUES.md`,
  `script-stats.json`, `qa.json`, `NTHU-BITE-English-Scripts.zip` - instructions,
  source/timing evidence, validation and a portable script bundle.
- `docs/proposal/PROPOSAL-PRESENTATION-GUIDE.md` - focused links to the English-only files.
- This handoff - actual results, limitations and prepared PR description.

## API / schema / shared-contract impact

None. No app, API, database, media, authentication, navigation, design token,
runtime dependency or build configuration changes. No database was opened.
The PowerPoint and its older bilingual notes/scripts were not modified. Do not
claim the revised English wording is synchronized to those embedded notes.

## Actual checks and results

- `python docs/proposal/speaking/build_documents.py` - passed: 35-slide source
  count, ordered exact coverage, speaker assignment/page mapping, three DOCX
  ZIP/XML readbacks and all spoken paragraphs present. Generated matching HTML,
  Markdown, word counts and timing estimates.
- `node docs/proposal/speaking/print_pdfs.cjs` - passed using installed Edge.
  The first attempt used an unavailable Playwright bundled browser; the script
  was updated to use the existing installed browser and rerun successfully.
- PDF readback with locally cached pypdf - passed: three pages per person,
  each speaker's complete speech present, no other speaker's paragraphs, and
  English-only text. Normalized whitespace at a wrapped compound word for text
  comparison; no spoken wording was changed to accommodate extraction.
- Source PPTX SHA-256 remained
  `c913eee75494bfb609cbbfab21fa4117d51f606ddf0c9dd7342e8e50fffdd617`.
- `python -X utf8 scripts/check_scope.py --owner together --base origin/main` -
  **failed** on the existing mixed workspace: 4,526 changed paths at that run.
  Full output is local `.cache/proposal-speaking-scope.txt`. No exemptions,
  ownership-policy changes or misleading comparison base were used. This is a
  shared documentation task; the gate's feature-owner mismatch is not a claim
  that the full mixed branch is ready to integrate.
- PDF visual review - passed: rendered/reviewed all nine pages together; speech
  and private cues are distinct, with no clipped text or split blocks. Text
  bounds checks also passed on all pages.
- Local HTML at 390px and 794px - passed for all three scripts: no horizontal
  overflow, 24px speech and exact paragraph match. This is browser viewport
  evidence, not physical-phone testing.
- Bundle CRC/payload hashes, local Markdown links and task-document whitespace -
  passed. See `docs/proposal/speaking/qa.json` for final results.
- Python app unit/API tests, TS typecheck/lint, app/manual UI and migrations:
  **not run**, because runtime code/contracts were not changed.
- Actual Word application display, Google Meet remote listening/privacy,
  physical devices and the complete live rehearsal: **not run**.

PDF QA libraries were installed only under the ignored
`.cache/proposal-speaking-qa/` for document inspection. Project dependencies and
lockfiles were not changed.

## Known problems / incomplete criteria

The script is ready for team rehearsal, not a guarantee of a five-minute delivery.
Word pagination can vary on another machine. The team must verify the selected
audience window, remote audio, automatic showcase, handoffs and total time.
The current PPTX is ignored and must be copied separately; the script bundle
does not include it. The old embedded bilingual notes remain a different wording.

## Integration notes and next agent instructions

Start at `docs/proposal/speaking/README.md`. Ruan is a suggested operator only;
the team can choose another person. Share the audience window continuously,
read the new standalone files privately, click once after slide 3, wait through
4-13, resume on 14, and let 34 advance to 35. Follow the established return turns.

Future edits should update `script.json`, regenerate the files and recalculate
the README's counts/timing. Preserve native PowerPoint edits; this builder does
not write to the deck. Isolate only this task's documents for human review.
No commit, push, public upload, PR submission or merge was performed.

## Security/privacy notes

No credentials, real user data, private photos, precise locations or team contact
addresses were copied into the script package. All artifacts remain local.
Google Meet guidance keeps the notes document outside the shared audience
window. No messages were sent to others and no paid service was used.

## Prepared PR description (not submitted)

Title: Add English proposal scripts for each presenter and Google Meet guidance

Add short English speech for the current 35-slide proposal, split into separate
Word/PDF files for all three presenters. Include slide numbers, return turns,
handoffs, automatic-showcase cues and a guide for reading privately while one
operator shares and advances PowerPoint. Match the opening clock and final
tagline to the actual deck; preserve the existing deck and bilingual notes.

Validation: slide/speaker coverage, DOCX XML and PDF speech readback, PDF layout
review, timing estimates, bundle integrity and unchanged PPTX hash. Remote Meet
audio/privacy, Word display and live rehearsal remain human checks. The scope
gate reports unrelated existing mixed-workspace changes; isolate task files
before review.
