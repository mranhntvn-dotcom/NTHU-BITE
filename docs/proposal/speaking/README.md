# NTHU BITE - English proposal speaking scripts

Prepared on 31 October 2026 for the current **35-slide interactive PowerPoint**.
The scripts use short sentences, follow the actual slide order, and keep the
existing three-person speaking assignments. All spoken text and private cues
are in English.

| Presenter | Editable Word | Ready-to-read PDF | Spoken words |
| --- | --- | --- | --- |
| Ruan Jin Ying | [Word](01-Ruan-Jin-Ying.docx) | [PDF](01-Ruan-Jin-Ying.pdf) | 155 |
| Zhang Ming Zhi | [Word](02-Zhang-Ming-Zhi.docx) | [PDF](02-Zhang-Ming-Zhi.pdf) | 170 |
| Lee Zhong Zhe | [Word](03-Lee-Zhong-Zhe.docx) | [PDF](03-Lee-Zhong-Zhe.pdf) | 153 |

Each PDF has three pages. Word pagination may vary with fonts or edits. Each
person's file includes every return turn, slide numbers, silent sections where
relevant, handoff directions and the next slide to show. Read the speech
paragraphs; keep bracketed directions private. The matching `.html` files also
open locally in a browser and adapt to a phone screen. `.md` versions are provided
for plain-text editing.

## Present on Google Meet

Read the [Google Meet setup guide](GOOGLE-MEET-GUIDE.md). The suggested arrangement
is one operator for the whole deck, with each presenter reading their own file.
On one laptop, run PowerPoint in a window, place the script beside it, and share
only the audience slide-show window. A phone can hold the script instead. The
guide includes two-monitor use, audio sharing, rehearsal and recovery steps.

The operator can use the [slide-by-slide cue sheet](OPERATOR-CUES.md). Click once
after slide 3, let slides 4-13 run without speech or clicks, and resume on slide
14. Slide 34 also advances automatically; Ruan closes on slide 35.

## Timing

There are **478 spoken words**. At 120 words per minute, speech takes about
3 minutes 59 seconds. Allowing 28.3 seconds for the showcase, 1 second for the
logo transition, and 20 seconds for pauses and handoffs gives about **4 minutes
48 seconds**. At 125 words per minute the same estimate is about 4 minutes
39 seconds. Actual reading and native animation timings vary. A full live
five-minute rehearsal has **not** been performed.

These are whole-presentation estimates, not countdowns to follow per slide.
Match the visible slide and the operator's cue sheet instead of rushing to an
unverified timestamp. [Machine-readable timing estimates](script-stats.json).

## Source and changes from the earlier scripts

Source: `artifacts/proposal-showcase-interactive/NTHU-BITE-Proposal-Interactive.pptx`.
Its actual slide XML was read, rather than assuming that the older narration
still matched. The opening now says **12:15** and **1:20**, matching the clock.
The closing uses the final slide's tagline. The new wording also distinguishes
delivery targets, optional extensions and unconfirmed mentor dates from results.

The original PPTX, its embedded bilingual notes, and the earlier bilingual
script files have not been changed. Use these new standalone English files to
deliver this version. The deck is in an ignored local artifacts directory and
is not included in the scripts ZIP; preserve it separately for the presentation.

## Regenerate the documents

Edit `script.json`, then run:

```powershell
python docs/proposal/speaking/build_documents.py
node docs/proposal/speaking/print_pdfs.cjs
```

The Python builder uses only the standard library. PDF printing uses the
repository's existing Playwright installation and installed Edge on Windows;
no app dependency or lockfile was added. Recheck the exported files and update
this README's word counts/timing after speech edits. If the PowerPoint changes,
review the slide mapping before regeneration. Do not regenerate or overwrite
the PowerPoint to update these documents.

Validation for this delivery is recorded in [qa.json](qa.json) and the
[task handoff](../../handoffs/SHARED-PROPOSAL-ENGLISH-SCRIPTS.md). Remote Meet audio,
screen-sharing privacy, actual Word display and the complete live rehearsal
remain checks for the team's presentation devices.
