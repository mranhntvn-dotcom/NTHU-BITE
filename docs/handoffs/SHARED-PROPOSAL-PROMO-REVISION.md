# SHARED-PROPOSAL-PROMO-REVISION Handoff

**Owner:** Shared documentation; direct user correction

**Agent:** Codex

**Branch / PR / Issue:** Existing workspace branch; no GitHub Issue supplied,
no branch switch or PR created

**Date:** 2026-10-29

**Status:** Ready for Review — corrected production brief only

**Owner scope / approval:** The user clarified fully rendered promotional
graphics/motion, AI English voiceover with a product-keynote delivery reference,
and AI Calories Cam as Good to Have. Prior messages supply the three names and
limit B to Social and C to Profile Page. This authorizes updating the brief,
not application contracts, new AI functionality or publication.

## Summary

Corrected the earlier face-recording interpretation. Prepared a current promo
brief with a fully rendered 12-scene/300-second visual plan, original synthetic
English voice direction, scene narration, actual member-role credits and a
labeled AI Calories Cam concept. Marked the previous production plan and
Shotcraft guide as superseded where incompatible.

## Changed files

- `docs/proposal/PROPOSAL-PROMO-BRIEF.md` — current production requirements, storyboard,
  English narration, original voice prompt and concept boundaries.
- `docs/proposal/PROPOSAL-VIDEO-PLAN.md` — historical-plan notice pointing to current brief.
- `docs/proposal/PROPOSAL-VIDEO-SHOTCRAFT.md` — current-direction notice; older recording
  instructions and execution prompt must not be followed unchanged.
- `docs/handoffs/SHARED-PROPOSAL-PROMO-REVISION.md` — this handoff/PR description.

## API / schema / shared-contract impact

None. Calories Cam is included only as a proposed Good to Have concept in the
video brief. No change to PRODUCT_SCOPE.md, runtime AI/nutrition behavior,
auth/privacy, ownership map, dependencies or databases. No app source, personal
recordings or saved data modified. No push, merge, deployment or upload.

## Actual checks and results

- Read the installed video-shotcraft instructions and reviewed relevant current
  video documents, source scope exclusion and user-supplied names/roles.
- Local Python document validation — passed: 12 contiguous scene intervals;
  9,000 frames / 300 seconds at 30 fps; matching S01–S12 narration sections;
  relative Markdown links resolve; required name, role, English AI-voice and
  labeled Calories Cam concept requirements appear; no trailing whitespace.
- Git whitespace check for the four task files — no diagnostics. Files are
  untracked in this workspace, so content was checked against `/dev/null` rather
  than assuming an empty tracked diff validates them; no-index status 1 with
  empty diagnostics represents a new-file difference.
- App tests, client checks, renders, voice generation/TTS provider checks,
  timed narration, styleframe/media review and independent film review — not
  run. No runtime or rendered-film acceptance is claimed.
- Feature-owner scope checker — not run for this shared documentation task
  amid existing mixed-owner dirty work; no base/exemption used to hide changes.

## Incomplete criteria and next steps

- Actual production mode remains unselected. The brief can guide the next
  styleframe/motion/voice test without asking the user for face recordings.
- TTS provider/model, permitted audio assets, safe demo candidate and official
  submission constraints remain to be established for production.
- Owners for Accounts/Login and Together were not supplied. Keep credits exact;
  do not infer those responsibilities from the old B/C role table. Balance and
  individual commitments need factual team evidence before assessed submission.
- AI Calories Cam has no working implementation or validated calorie model in
  this task. Keep `Good to Have · Concept Preview` visible.
- Name pronunciation is not guessed: the voice draft uses Member A/B/C while
  the real supplied names appear in visual credits.

## Security and privacy

No face/voice cloning or personal media processing. The voice brief describes
general product-launch delivery using an original synthetic voice. App surfaces
require safe synthetic data; camera/calorie concept art is explicitly editorial.

## Prepared PR description

**Title:** docs: revise proposal as a rendered promo with AI English narration

Replace the earlier face-recording direction with a current graphics/motion
production brief. Add original synthetic English voice direction, a 300-second
storyboard/script, corrected member roles and a labeled AI Calories Cam Good to
Have concept. Flag the earlier video guides as superseded where incompatible.

Documentation checks validate timing, links, narration coverage and whitespace.
No app behavior, AI feature, voice audio or video was implemented or rendered.
