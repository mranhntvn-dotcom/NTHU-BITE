# SHARED-PROPOSAL-PYTHON-BGM Handoff

**Owner:** Shared proposal media, direct user assignment  
**Agent:** Codex; HyperFrames sound/media and existing GSAP production guidance  
**Branch / Issue / PR:** Existing `feature/accounts-together-reform`; no supplied Issue or opened PR  
**Date:** 2026-10-31  
**Status:** Audio assets and bilingual review draft; final media QA recorded in artifact reports

## Scope and authorization

The user explicitly requests Python-generated cheerful, enthusiastic, optimistic
BGM, coordinated motion/transitions with many SFX, and the full English and
Vietnamese narration. That instruction overrides the skill's default against
procedural composition. The Vietnamese file is the specifically requested review
translation; it does not change the project's English interface/submission plan.

Scope: new `artifacts/proposal-promo-motion/**`, the music/status paragraphs of
`docs/proposal/PROPOSAL-PROMO-MOTION-PLAN.md`, and this handoff. HEAD remains
`46b1f797614ab04d966f4d207de28013ec5ea970`. Preserve all unrelated dirty work.
No app/API/schema/auth/navigation/token/ownership/dependency changes.

## Implementation and delivery

- Original 300-second Python/NumPy composition, C-major palette with add9/seventh
  colors, plucked FM keys, soft chord pads, buoyant bass and synthesized percussion.
  Four/eight/sixteen-bar variation, lighter planning sections and a closing tonic.
- 120 BPM / 4/4, 15 frames per beat, 60 frames per bar at 30 fps.
- Music-only WAV/MP3, SFX stem and music+SFX WAV/MP3 listening preview.
- 56 provisional action/transition cues in `cue-sheet.json`, with 600 beat marks,
  scene boundaries, frame indices and actual SFX-transient scheduling metadata.
- Reused four existing local ElevenLabs SFX sources: ceramic, cloth, tap, whoosh.
  No new cloud request/quota consumed. Existing source audio remains untouched.
- English narration extracted verbatim from the previous plan: 548 words.
  Twelve Vietnamese review translations; JSON, separate text and bilingual Markdown.
- Reproducible Python generator and artifact README/provenance/QA reports.

Media artifacts follow the existing ignore policy. This task does not claim a
new video render or actual motion synchronization: the cues are available for
future HyperFrames/GSAP editing and must conform to real narration/capture.

## Validation and limitations

Generator syntax and resulting audio/cue/narration checks are recorded in the
artifact's `reports/audio-qa.json`. The first mastering attempt hit trailing
FFmpeg output in JSON parsing; changed to JSONDecoder.raw_decode and reran.
No failed attempt is represented as successful output.

Final checks passed: all four PCM stems exactly 300 seconds, stereo 44.1 kHz;
both complete MP3s decode; no clipped samples. Music measures -18.00 LUFS /
-2.17 dBTP; effects preview -17.02 LUFS / -1.87 dBTP. Fifty-six cues lie on the
15-frame grid inside their scenes. Measured 100ms SFX/bed ratios are minimum
2.19 dB, median 5.24 dB after per-cue matching/local music dips. All twelve
bilingual sections are present. These are signal measurements, not listening.

FFmpeg was absent from PATH; reused a cached imageio-ffmpeg wheel as a local
tool in the media directory. Existing NumPy media environment is used read-only;
no package installed into the application or previous environment.

Subjective listening, final voice ducking, actual app capture, native playback,
HyperFrames motion/MP4 export and app regression suites are not performed here.
The current bilingual script retains the planning/credit caveats from the prior
draft; team-credit and mentor-date evidence remains unresolved before submission.

Scope check `python3 scripts/check_scope.py --owner food --base origin/main`
FAILED across 4,533 paths in the existing mixed/shared branch. No exemptions or
base manipulation used. No commit/push/merge or course submission performed.

## Security and reproduction

No keys, saved DB, private photos, precise locations or identities uploaded. BGM
contains no music samples; SFX provenance points to existing generated local
assets. Use README commands and the explicit FFmpeg path to reproduce; do not
include tools/env/dependencies/private data in a future editable archive.

## Prepared PR description

**Title:** media: compose Python proposal BGM and prepare bilingual narration

Create an original upbeat five-minute Python score, separate music/SFX previews,
and a 120-BPM frame/beat cue map for the proposal's future motion edit. Provide
all twelve narration sections in English and the requested Vietnamese review
translation. Update the production plan's music direction without app changes.

Validation: consult artifact audio QA for exact measurements. Voice recording,
final audiovisual synchronization and subjective listening remain pending.
