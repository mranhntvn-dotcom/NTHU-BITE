# SHARED-PROPOSAL-FULL-HYPERFRAMES Handoff — editable full proposal film

**Owner:** Direct leader media assignment (shared proposal assets)  
**AI agent used:** Codex; independent visual review under HyperFrames skill  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no Issue invented, no PR opened  
**Date:** 2026-10-31  
**Status:** Ready for Review — editable draft; requested-song source pending

**Owner scope / base commit:** Media project and dedicated proposal documentation;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`; scope gate uses available
`origin/main`. Existing workspace contains extensive unrelated changes.

**Shared changes and approval links:** Direct conversation approved visual sample,
full editable film, revised music/showcase and durable editing rules. No repository
ownership/API/schema/build-config approval was inferred. No full MP4 is authorized.

## Summary (human-readable)

Built the complete five-minute proposal as editable HyperFrames HTML/GSAP with
English narration and aligned captions. The 32–52-second product showcase is
voice-free between the lunch story/app definition and problem/users. Core journeys
precede extras; team introduction precedes simple assignments; all three collect
campus data; weekly personal deliverables run through 27 December; two professional
mentor objectives precede a sharp native-font flying-letter outro.

Narrated sections use a newly composed soft 100-BPM Python key/pad score with
speech-aware ducking. The requested “3 Strikes” recording was not available locally;
the showcase uses a conspicuously labelled original temp and replacement slot.
No streaming audio was ripped and no paid service/purchase/overage was used.

## Changed files

- `artifacts/proposal-promo-motion/full-film/` — complete local ignored project:
  root timeline, 15 scenes, caption scene, editable variables, frozen screenshots,
  local fonts/GSAP, voice/effects/music sources, separate audio tracks, timing and
  cue metadata, build/audio/QA helpers, review reports and snapshots.
- Project `DESIGN_LANGUAGE.md`, `CONTINUE.md`, `REVIEW.md`, `README.md`, `SPEC.md`,
  `STORYBOARD.md`, `AGENTS.md` — visual/editorial contract, actual verification,
  music replacement steps and constraints for later sessions.
- Project `SCRIPT-REVIEW-EN-VI.md` — exact current English narration and requested
  Vietnamese review translation; `script.json` is the speech source of truth.
- `docs/proposal/PROPOSAL-FILM-EDITING-GUIDE.md` — durable repository continuation entry.
- `docs/proposal/PROPOSAL-PROMO-STORY-V2.md` — earlier brief now points to the approved full
  film and explicitly supersedes its earlier ten-second-only gate.
- This handoff. No app or API file was edited in this media task.

The artifact folder is ignored, so Git documentation alone does not preserve the
film. Keep/copy the whole local folder, including media and HyperFrames history.
Do not attribute other dirty branch files to this task or stage them with it.

## API / schema / shared-contract impact

None. No DB migration, app dependency, authentication/navigation change or shared
product-token edit. Film-only color/type rules do not change the app design system.
Existing synthetic Expo screenshots are illustrative replays, not a newly run demo.

## Actual tests and results

- HyperFrames 0.8.220 `check --json` — passed: zero errors; runtime/layout/contrast/
  craft/audio passed. Two deliberate duplicate-image discovery lint warnings remain
  for separate context/detail crops in Discover/Planner. Optional motion checker
  disabled; no claim of continuous-motion automated verification.
- `scripts/qa_project.py` through existing media Python environment — passed:
  300 s / 9000 frames, 15 scenes, 14 voice tracks, 388 words, 74 caption phrases;
  voice/captions absent at 32–52 s; all runtime assets local; native-font outro;
  no full-film MP4. Mix -19.57 LUFS / -3.29 dBTP; quiet voice/bed >=9 dB.
- Snapshot review — all four beat sheets, four phone sheets and fourteen scene
  boundary strips inspected, plus correction/budget frames. Independent reviewer
  confirmed the concrete filter/avatar/account-continuity P1 corrections.
- Preview HTTP 200 — `http://127.0.0.1:3025/#project/full-film`; background server
  intentionally left running. `reports/preview.json` records the managed session.
- `python3 scripts/check_scope.py --owner food --base origin/main` — failed against
  the existing mixed/shared workspace (4537 changed paths). Exact latest output is retained
  in project `reports/scope.json`; no exemption or misleading base was used.
- App Python/API tests, TypeScript lint/typecheck, native-device UI, subjective
  listening, full MP4 render and final export review — **not run**, outside this
  media-only assignment or explicitly deferred by the user.

## Known problems / incomplete criteria

- Actual requested commercial recording absent; temporary 120-BPM showcase beat
  grid is not measured Terror Jr timing. Replace source and conform real beats.
- Two emails and all avatars intentionally pending. Ruan Jin Ying is confirmed
  Leader, `monsieur.anhntvn@gmail.com`; existing Chinese names are preserved.
- Accounts/Together contributor credits and actual mentor dates/evidence unconfirmed.
  Timeline/checkpoints are proposed, not claims of completed work.
- Dense UI/calendar and weekly tables benefit from full-screen landscape; 360-pixel
  source-interface microtext is not uniformly legible. Main headlines/captions lead.
- Audio was measured, not heard. Human pronunciation/music/pacing review still needed.
- Existing ElevenLabs free usage is 9749/10000; extension off. All takes cached;
  do not auto-regenerate or make paid calls. No credentials are bundled.

## Integration notes and next agent instructions

Read `docs/proposal/PROPOSAL-FILM-EDITING-GUIDE.md`, then project DESIGN_LANGUAGE.md,
CONTINUE.md and REVIEW.md. Open the full-film project, not the old ten-second
visual-proof sample or Remotion predecessor. Verify preview before giving its URL.
Use `npx --offline hyperframes preview --background --port 3025` in that folder
if it needs restarting. Preserve Studio/manual edits through HyperFrames history;
do not blindly rerun the generator. See README for explicit music replacement.

No full MP4 until the user's later explicit approval. No course upload, public
publish, push, merge, branch switch, stash or bulk staging was performed/requested.

## Security/privacy notes

No private portraits or precise locations were added. Team contact is user-supplied;
two missing contacts remain placeholders. Existing synthetic screenshots retain demo
labels. Existing ElevenLabs OAuth was used through its CLI without exposing keys;
only media/alignment metadata was copied. Source assets are local at playback.

## Prepared PR description (not submitted)

Title: Add editable five-minute NTHU BITE proposal film and continuation guide

The approved promo direction now has a full 300-second HyperFrames draft with a
silent product showcase, narrated feature journeys, team/weekly plans and native
flying-letter outro. Separate voice/music/effects tracks and persistent design rules
support later edits. The requested Terror Jr recording remains a labelled temp slot;
no full MP4 was exported.

Validation: HyperFrames check and source/audio QA passed; snapshot review completed.
Two intentional repeated-image lint warnings remain. Repository scope gate fails on
the pre-existing mixed workspace; isolate media/docs before preparing an actual PR.
No application API/schema/dependency changes or app regression-test claims.
