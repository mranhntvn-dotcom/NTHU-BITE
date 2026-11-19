# SHARED-PROPOSAL-PROMO-UPGRADE Handoff

**Owner:** Shared video production, direct user assignment  
**Agent / skills:** Codex; video-shotcraft, HyperFrames, ElevenLabs TTS/SFX  
**Branch / PR / Issue:** Existing workspace branch; no supplied Issue or PR  
**Date:** 2026-10-30  
**Status:** Ready for Review — final exports verified, editable source packaged

## Scope and authorization

The user explicitly requested implementing the revision, generating ElevenLabs
voice/SFX, rendering two versions, testing and delivering an editable project.
Autonomous free creation and unattended continuation are authorized. Changes
are isolated to `artifacts/proposal-video-revision`, this handoff and its task
checkpoint. The original video and mixed-owner application work remain in place.
No application contracts, dependencies, DB, runtime or ownership rules change.

## Implementation

- Staged headlines, descriptions and supporting points; screenshot camera entries
  and bounded crops; sequential member emphasis and individual timeline progress.
- Hook phases aligned to the actual spoken questions/reveal. Twelve rubric scenes
  retain their original 9,000-frame allocation.
- Actual locally rendered 300-frame HyperFrames close, consumed by Remotion;
  exact supplied names and original tagline remain visible.
- Actual ElevenLabs George/v4 original stock narration: twelve scenes, two intro
  takes, 245.420408 seconds of source speech. No speed-up or real-person cloning.
- Six generated SFX sources, 35 relative cues, original quiet 120-BPM score,
  narration sidechain ducking, voice/SFX/music stems and timestamp-based captions.
- Exact sample-count audio finalization addresses the prior AAC container tail
  while preserving every video frame. Both mixes use the same picture master.

## Main artifacts

`artifacts/proposal-video-revision/` contains editable `src/`, separate
`hyperframes/` and `audio-tools/` projects, frozen `public/` assets, production
scripts, `STORYBOARD.md`, captions/narration, cue sheet, provenance and README.
Credentials and local environments are excluded from the explicit archive allowlist.
The directory remains under the existing artifacts ignore rule; it is local,
not source that was silently committed or uploaded.

## Actual checks

- TypeScript check: passed after visual/audio integration.
- All twelve source narrations fit their scene slots; 102 actual-timestamp
  captions are nonoverlapping and contained in their scenes: passed.
- HyperFrames check: passed, zero warnings/errors. Actual local render:
  1920×1080, 30 fps, 300 frames, 10 seconds; decoded frame inspection performed.
- Twenty-second integrated sample: rendered, full decode passed; representative
  exported hook/problem frames inspected. Its AAC tail is not the final mux.
- Final delivery loudness independently measured: -16.43/-16.32 LUFS; true
  peaks -1.76/-1.85 dBTP. Encoded sample peaks -1.8/-1.9 dBFS. No clipping.
- Both final MP4s: full decode passed, 1920×1080/30 fps/H.264+AAC, exactly
  300.000000 seconds for video/audio/container, 9,000 frames each.
- All 9,000 picture frames identical between versions. Forty-one final QA frames
  extracted; all twelve source-speech timing probes measured zero lag.
- Independent final review inspected 28 scene frames and 33 seam frames; sampled
  speech probes also measured zero lag. No material visual/encoding defect found.
- QA helper initially failed due unescaped commas in its FFmpeg select filter;
  corrected and rerun successfully. The failed log is preserved.
- Workbench comparison: white/product/closing samples match; opening food-photo
  region differs by about 4% of frame pixels (max channel difference 23). This
  editor-preview parity limitation is documented; native composition is authoritative.
- Original output hashes rechecked unchanged. Archive explicitly excludes credentials
  and local dependencies; packaging records its own file count and checksum.
- App tests, physical-device playback, course portal and auditory listening:
  not run. No application code changed; this is a media-production task.

## Factual limits and remaining review

Sound was generated and measured, not heard. Human listening remains necessary
for subjective delivery, pronunciation, musicality and artifacts. The mentor
section is an honest proposed process; actual individual records, official dates
and contribution balance were not supplied. No invented completion claims or
new feature-owner assignments fill those gaps. Calories Cam stays visibly
`Good to Have · Concept Preview`. Supplied member roles remain A Food/Python
Planner, B Social only, C Profile Page. A short match-screen hold is a minor
review limitation; mutual consent and authorized chat remain explicit in copy.

## Security and access

Only the public proposal text and abstract SFX descriptions were submitted to
ElevenLabs. Authenticated Free access and disabled extension were verified;
no subscription, credit purchase or overage change. The key is local to the
ignored revision environment and never included in delivery archives. Real app
captures are frozen synthetic demo states, not personal media or saved data.

## Continuation

The verified full/no-BGM MP4s and editable ZIP are under the revision out/
directory. Reproduction is documented in README.md; check technical-report.json
and independent-final-review.md before subsequent edits. Human listening, factual
team evidence and official dates remain explicit follow-ups. The project is local;
no push, merge, publication or submission occurred.

## Prepared PR description

**Title:** media: upgrade the proposal with ElevenLabs narration and product motion

Improve the existing five-minute proposal with speech-aligned hook typography,
staged real-app demonstrations, readable member/timeline graphics and a locally
rendered HyperFrames closing composition. Generate consistent original ElevenLabs
narration and six reusable SFX, mix separate stems and rebuild actual-timestamp
English captions. Preserve the rubric, supplied roles and concept labels.

The isolated revision preserves the original video and application workspace.
Actual media validation, final limitations and reproducible commands are recorded
in the handoff and QA reports. Generated deliverables remain local; no push,
merge, publication or submission was performed.
