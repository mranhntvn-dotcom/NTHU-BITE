# SHARED-PROPOSAL-VIDEO-RENDER Handoff

**Owner:** Shared video production; direct user assignment

**Agent / skill:** Codex / video-shotcraft

**Date:** 2026-10-30 (production began 29 October)

**Status:** Checkpoint saved at user's request — renders complete; final QA pending

**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no supplied
GitHub Issue, branch switch, commit, push, PR creation, merge or upload.

## Scope and authorization

The user explicitly instructed creating the video using video-shotcraft after
reviewing the custom production recommendation and rubric-aligned brief. Execute
custom autonomous production within that brief: five minutes, English original
AI voice and graphic/motion rendering, no member filming, exact supplied roles,
AI Calories Cam explicitly Good to Have. Assessment content follows proposal.png.

Use an isolated project under `artifacts/proposal-video`, already excluded by
the repository's `artifacts/` ignore rule. Do not change application dependencies,
auth/privacy, navigation, tokens, schemas or saved data. Existing mixed-task dirty
work remains in place. The task reference is a local label, not an invented Issue.

## Implementation and artifacts

- `artifacts/proposal-video/src/` — 12-scene Remotion composition, one 9,000-frame
  timeline, English word-timed captions and workbench manifest.
- `artifacts/proposal-video/scripts/` — capture, original neural narration,
  original ambient sound, render, technical QA and reproduction helpers.
- `artifacts/proposal-video/public/` — permitted generic food photography,
  synthetic real-app screenshots, local fonts, frozen narration and audio.
- `artifacts/proposal-video/reference/` and `design-spec.md` — production brief,
  selected exact Shotcraft recipe/demo sources, Gallery references and decisions.
- `artifacts/proposal-video/README.md` and provenance manifests — editable-project
  instructions, actual source/build/working-tree identity and asset sources.
- `docs/handoffs/SHARED-PROPOSAL-VIDEO-RENDER.md` — this handoff and PR description.

The real app captures use the existing Expo web export and actual FastAPI
TestClient over the existing stdio bridge, migrated disposable synthetic SQLite
and synthetic media. Accounts are fictional. Screenshots include successful
filtering, budget planning/save, Social posting, Profile editing, mutual matching,
chat and recipient acceptance of a meal date. They do not establish native-device
or live TCP/CORS acceptance. The saved user database was not used or migrated.

The custom video preserves supplied roles: A 張明智 Food/Python Planner;
B 李仲哲 Social only; C 阮進英 Profile Page. Responsibilities, support and
dated outputs are clearly proposed where the team has not confirmed them.
No Accounts/Together ownership or checkpoint compliance is fabricated.

## API / schema / dependency impact

No application contract or runtime change. The separate video project pins its
own Remotion, React, Playwright and TypeScript versions. Its Python virtual
environment contains video/capture tools; versions are recorded in
`requirements-video.txt`. These packages do not replace the client's or backend's
environment. Global browser caches and the skill's editing workbench were set
up as local production tools.

## Actual verification

- Separate-project TypeScript check — passed.
- Disposable real-app capture — passed for the recorded states; no browser
  page errors in the capture manifest. No application test suite was rerun.
- Neural narration — generated 12 scenes using stock en-US-GuyNeural, rate -12%,
  pitch -2Hz; actual source clips total approximately 263.47 seconds. All clips
  and 99 English caption cues fit their assigned scene intervals.
- Subtitle layout measurement — widest 64px caption approximately 1,429px inside
  1,674px available text space; minimum cue duration 0.5 seconds.
- Ten-second motion test and per-scene still renders — performed and inspected;
  an independent reviewer identified changes subsequently applied to actual
  chat coverage, timeline timing, checkpoint graphics and caption size.
- Workbench visual parity — passed at six sampled frames
  105/1830/5070/7210/7950/8950 with zero differing pixels in the reported run.
- Both full exports — rendered successfully: 1,920×1,080, 30fps, H.264/AAC;
  approximately 31.4 MB each. Paths and SHA-256 values are saved in the checkpoint.
- Initial exported-file duration check — **failed** the 300.05-second threshold:
  the main MP4 container reports **300.053333 seconds** despite 9,000 video frames.
  This appears at the audio/container boundary and needs investigation/correction
  before claiming compliance with a strict five-minute limit.
- Whole-file decode, BGM/no-BGM all-frame parity, measured output audio sync,
  final exported QA-frame inspection and independent final review — not yet
  completed. The technical script stopped at its duration assertion; later
  checks must not be described as passed.

App/backend unit suites, client lint/build, physical-device playback and course
upload checks are outside the performed production checks. No Food/Social/Together
scope checker was used for this shared production task in a mixed-owner dirty
workspace; no misleading base or exemption hides unrelated work.

## Saved progress and continuation

The user explicitly requested saving progress. Durable machine-readable state:
[PROPOSAL-VIDEO-RENDER.json](../checkpoints/PROPOSAL-VIDEO-RENDER.json), also copied
to `artifacts/proposal-video/checkpoint.json`. It records exact output paths,
sizes/hashes/stream metadata, requirements, completed checks, the duration failure
and remaining work. The complete editable project and generated media remain in
the local ignored artifacts directory; they have not been committed or pushed.

Start by inspecting `out/qa/technical-check.log` and stream durations. Correct
the 53ms container overrun without dropping video content or desynchronizing
narration. Then run `.venv/bin/python scripts/qa.py` from the video project and
finish independent exported-media review. The existing clean-context reviewer
`proposal_final_review` completed preliminary source/reference checks but has not
certified either final export. On a new session, use a new clean-context reviewer.
Prepare the source ZIP and final delivery only after those checks.

## Security and factual limits

No private data, portraits, credentials or precise GPS were exported. Only the
public English proposal script was sent to the stock neural speech service.
No real person's voice recordings were supplied or cloned. The core app retains
its local-first behavior; online speech generation is a production-only step.

Food photographs are generic permitted illustrations, not verified campus menu
evidence. Calories Cam remains an explicitly labeled concept with no fabricated
calorie prediction or new AI implementation. Official mentor dates, actual
contribution balance and unassigned shared-feature ownership still require the
team's factual review before submission. No maximum-score claim is made.

## Prepared PR description

**Title:** media: render the rubric-aligned NTHU BITE proposal video

Create an isolated editable Remotion proposal film using video-shotcraft's
camera/motion workflow, original English neural narration and real synthetic-demo
app captures. Preserve all four proposal.png criteria, supplied member roles,
readable individual timelines and a labeled AI Calories Cam Good to Have concept.

The app and saved data remain unchanged. Production checks include TypeScript,
capture-state validation, timed narration/captions and workbench visual parity.
Final media-check results and limitations are recorded in the handoff and QA
reports. Generated media/tool environments remain outside normal app source.
