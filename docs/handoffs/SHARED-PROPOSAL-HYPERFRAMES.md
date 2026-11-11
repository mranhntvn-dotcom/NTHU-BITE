# SHARED-PROPOSAL-HYPERFRAMES Handoff

**Owner:** Shared proposal media, explicit direct assignment  
**AI agent / skills:** Codex; HyperFrames family and ElevenLabs audio skills only  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no supplied Issue or created PR  
**Date:** 2026-10-30  
**Status:** Ready for Review

**Owner scope / base commit:** New `artifacts/proposal-video-hyperframes/` and this
handoff. Workspace HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`;
`origin/main` `2ff1ee404043447685448eb9946331c8c1effb26`.
**Shared changes and authorization:** The user directly requests continuing the
promo using only HyperFrames and ElevenLabs skills. This supersedes the earlier
Remotion/Shotcraft production method for this separate cut. The mixed dirty
workspace was preserved; no branch switch, reset, stash or app refactor occurred.

## Summary

Rebuilt the entire five-minute proposal as twelve native editable HyperFrames
HTML/CSS/GSAP scenes plus a caption composition. No Remotion visual runtime,
Shotcraft component or pre-rendered scene video is consumed. Preserve the approved
rubric, 9,000-frame allocation, English narration and supplied member roles.

Reuse the previously completed ElevenLabs George/v4 narration and six generated
effects, plus the existing original local score and two measured mixes. No new
ElevenLabs request, subscription, credit use or audio model substitution occurred.
Captions retain all 102 actual-alignment cues. Intro, product stages, member rows
and individual dates were restaged with solid BITE accents and bounded 2D crops.

## Changed files and deliverables

- `artifacts/proposal-video-hyperframes/index.html`, `compositions/`, `assets/`:
  native scene hosts, static timed tags, local fonts/media and original audio takes.
- `SPEC.md`, `STORYBOARD.md`, `TRANSLATION_NOTES.md`, `REVIEW.md`, `README.md`:
  production decisions, editable-import levels, reproduction and limits.
- `scripts/`: authoring/import, isolated Together capture, exact-length delivery,
  media QA, speech probes and allowlisted editable packaging.
- `reports/`: actual HyperFrames check, visual review, disposable capture evidence,
  render/QA logs and technical measurements.
- `out/NTHU-BITE-HyperFrames.mp4`: full mix, 36,166,802 bytes.
- `out/NTHU-BITE-HyperFrames-no-bgm.mp4`: same picture without music, 34,826,754 bytes.
- `out/NTHU-BITE-HyperFrames-editable.zip`: portable authored HTML and frozen media;
  dependencies, credentials and machine-specific tool links are excluded.

The artifact directory remains under the existing ignore rule, rather than being
silently committed. Previous video projects are read-only sources and remain
separately available. No API, DB schema, authentication, navigation, app build
configuration, ownership policy or feature contract changed.

## Actual checks

- Source-import lint: eight files, zero blockers/warnings, nine asset-path infos.
- Final `hyperframes check --json`: passed, zero errors/warnings, including layout,
  contrast, runtime, craft and audio. All 61 copied/captured asset hashes verified.
- `snapshot --review`: five beat sheets, five phone sheets and eleven seam strips.
  Independent visual review found two P1 crops and no P0; both were fixed and
  independently confirmed. An eight-frame match probe and six focused correction
  frames were also captured. Two closing frames compared with the previous cut;
  native closing layout/content is preserved, while the caption layer is restyled.
- Two fresh Together screenshots: actual Expo web + FastAPI TestClient with
  disposable synthetic SQLite/media. Pass/Like controls and the real chat message
  are visible. The fixture cleaned its temporary data; saved DB/media were unused.
- Local preview: HTTP 200, background preview verified at
  `http://localhost:3002/#project/proposal-video-hyperframes`.
- HyperFrames 0.8.220 delivery render: passed, all 9,000 frames, hardware BeginFrame
  capture, approximately 72.6 seconds. All picture originates in this renderer.
- Both final MP4s: full decode passed; H.264/AAC, 1920×1080, 30 fps; video, audio
  and container each exactly 300.000000 seconds; 9,000 identical decoded frames
  between full/no-BGM versions. Twenty actual export frames extracted for QA.
- Loudness: full -16.43 LUFS / -1.76 dBTP; no-BGM -16.32 LUFS / -1.85 dBTP.
- Twenty-four speech probes against original ElevenLabs takes: all 0 ms lag at
  1 ms resolution; minimum correlation 0.954641. All source narrations fit their
  slots; 102 caption cues are ordered, nonoverlapping and within the full timeline.
- Editable archive: 108 allowlisted files, 139,980,159 bytes; ZIP CRC verification
  passed. SHA-256 and credential/dependency exclusions are recorded in
  `out/package-manifest.json`. Python helper syntax compilation passed.
- QA initially misparsed `data-var-src` as a path; corrected and rerun. A fixed
  speech window crossed a quiet S07 region; switched to maximum-energy source
  windows while retaining the correlation gate. Both initial failure logs remain.
- `check_scope.py --owner together --base origin/main`: failed across 4,510 paths
  in this pre-existing mixed/shared workspace, including installed skill files
  and unrelated app work. This media task has no exclusive feature owner. The
  global failure is not hidden or bypassed; no policy/base exemption was applied.
- App Python/TS suites, physical-device playback, perceptual listening and course
  upload/acceptance: not run. Application behavior was not changed.

## Known limitations and human follow-up

The agent measured sound but did not hear it. Listen for delivery, pronunciation,
music and artifacts. Some reused SFX retain approximate timing from the earlier
cut. Detailed names, role/timeline rows and app controls need landscape/full-screen
viewing; titles/captions remain legible in the 360-pixel review sheets.

Accounts/Together contributor credits, actual contribution balance and official
mentor dates remain unconfirmed. Plans stay proposed, without fabricated progress.
Calories Cam remains visibly `Good to Have · Concept Preview`.

Native scene text, motion and timing are editable; screenshot pixels and recorded
audio remain media. This is a deliberate redesign, so no pixel-perfect migration
claim is made. See TRANSLATION_NOTES.md. Render-ready HTML/assets work independently;
the optional authoring/capture helpers require the original workspace inputs.

## Security and integration

No private accounts, personal images, GPS, access tokens or API keys entered the
video or archive. No new external audio synthesis occurred. Media and fonts are
local; CLI setup may fetch its runtime. No push, merge, deployment or submission.
The local preview remains available for editing; Edit with Framey opens the
HyperFrames desktop app. Source/media delivery is local only.

## Prepared PR description

**Title:** media: rebuild the proposal promo entirely in native HyperFrames

Replace the mixed-renderer proposal with a separate five-minute native HyperFrames
cut, reusing completed ElevenLabs voice/effects and the original score. Add editable
scenes/captions, actual Like/Pass and chat evidence, full/no-BGM MP4s and a portable
source archive while preserving the rubric, roles and explicit concept labels.

Final HyperFrames checks, full media decode, duration/frame/loudness checks and 24
source-speech timing probes pass. Independent visual findings were fixed. Listening,
actual team evidence, phone playback and course submission remain human follow-up;
the mixed-workspace scope gate remains visibly failed.
