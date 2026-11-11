# SHARED-PROPOSAL-FILM-REBUILD Handoff — story-led proposal film

## Latest follow-up — V2 demo repair (2026-10-30)

The user rejected the cropped demo blocks, limited motion and previous BGM.
Current source adds 24 actual desktop captures, complete viewport establishing
shots, eased whole-control lifts/returns, cursor/ripple motion and an independent
review. Authored text geometry is measured in-browser after fonts load. Name/role,
freeze-note/date and NTHU/BITE spacing were corrected; the logo-dot landing moved
with the wordmark. The budget flash, cropped chat bubble and invalid chat cursor
were also corrected after independent review. No application source changed.

Music is replaced with Funkorama by Kevin MacLeod, CC BY4.0, with visible closing
attribution. See MUSIC-CREDITS.md. Existing ElevenLabs voice/SFX stay aligned.
No paid Music API call or subscription change was made. V2 masking measurement:
minimum active-window voice/bed 8.07 dB, no windows below6dB; not human listening.

Typecheck and full caption/source integrity pass. New rendered source frames were
inspected; encoded V2 inspection is still pending at this save. The automatic
`scripts/finish-v2.py` pipeline validates the completed geometry sweep, renders
`out/render-v2-master.mp4`, exports `NTHU-BITE-Demo-v2` full/no-BGM films, runs
media/speech QA, extracts encoded frames and creates the V2 editable ZIP. It
writes failures and step status to checkpoint.json; read that before resuming.
Do not substitute old MP4s or infer success from the existence of pipeline code.

Current preview: http://localhost:3010/BiteFilm. Caption geometry and stage
frames are under reports/v2 and out/qa. Original films/ZIP remain preserved.
All status/results below describe the original delivery unless explicitly V2.

**Owner:** Direct user media task (shared artifact)  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no Issue supplied, no PR created  
**Date:** 2026-10-30  
**Status:** Ready for Review — final exports and technical QA complete; human listening pending

**Owner scope / base commit:** New `artifacts/proposal-film-rebuild/**` and this
handoff only. Workspace HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`;
`origin/main` `2ff1ee404043447685448eb9946331c8c1effb26`.

**Shared changes and approval:** Direct user instruction authorizes a full video
restart, autonomous design decisions, HyperFrames story, Remotion/iArt animation,
ElevenLabs speech/SFX and progress checkpoint near usage limit. No shared runtime
contracts or policies changed.

## Summary

The new film uses a lunch-break story, a single table dot flying into the BITE
wordmark, photographic circles, large real action/result crops and a persistent
three-owner calendar. It retains the white/ink/pink/purple palette and complete
proposal content. Installed iArt caption/infographic/lower-third skills are the
requested iArt source; no iArt cloud service was used.

13 fresh ElevenLabs v3 takes, including two selective refinements, are aligned
with 612 actual words, 136 semantic caption phrases and exactly 9,000 frames.
Two new foley generations join six existing ElevenLabs effects. The existing
original procedural score is reused with a new entrance and speech ducking.

## Changed files

- `artifacts/proposal-film-rebuild/src/**` — complete new Remotion picture and clock.
- `artifacts/proposal-film-rebuild/public/**` — frozen audio, local fonts, generic
  food photography, 4× actual synthetic screenshots and an actual food-photo avatar.
- `artifacts/proposal-film-rebuild/scripts/**` — capture/generation/timing/mix/render/
  export/QA/package helpers, isolated from the app dependencies.
- Project story/spec/review/content/provenance/readme/PR docs and checkpoint.
- This per-task handoff. All other existing edits are pre-existing mixed-task work.

## API / schema / shared-contract impact

None. No application source, saved database, shared design tokens, ownership
policy, API or migration changed. Capture invokes the existing FastAPI TestClient
and web UI against disposable synthetic SQLite/media, not a live TCP deployment.
The actual Unmatch access test changed 200 → 404. A closed-chat UI capture failed;
the film clearly labels its API result graphic instead.

## Actual checks and results

- `npm run typecheck` — passed after final picture correction.
- `.venv/bin/python scripts/qa.py --content-only` — passed: 13 scenes, 9,000 frames,
  full source/alignment/caption text integrity, ordering/bounds/containment and font
  width; 612 words, 136 phrases, widest 1,112.72 px.
- Actual synthetic UI capture — completed search/filter/plan/save/post/audience/
  avatar/bio/consent/Like/match/chat/meal acceptance/Unmatch flows. This is media
  evidence, not a comprehensive application regression suite.
- Independent visual review — first direction revised; no remaining P0 in the
  fresh second review. All reported material P1s addressed, including API footer.
- `python3 scripts/check_scope.py --owner food --base origin/main` — failed against
  the pre-existing mixed workspace. No exemption or base manipulation used.
- `.venv/bin/python scripts/qa.py` — passed for both final exports: full decode,
  H.264/AAC, 1920×1080, 30 fps, 9,000 frames and exactly 300.000000 seconds for
  video/audio/container. Full mix -16.01 LUFS / -1.66 dBTP; no-BGM -16.03 / -1.70.
- `.venv/bin/python scripts/speech-sync.py` — passed all 26 encoded probes;
  0 ms offset at 1 ms resolution, minimum correlation .989114. This samples one
  spoken 1.2-second window per source per export, not every phoneme.
- `.venv/bin/python scripts/decoded-frames.py` — 218 actual encoded samples;
  all 19 sheets inspected. No visible caption overflow/missing image; corrected
  API label, six calendar periods, logo arc and closing benefits verified.
- `.venv/bin/python scripts/audio-balance.py` — after additional music-only
  lookahead protection, minimum active-window voice-over-bed 8.13 dB, median
  18.55 dB; no 200 ms active windows below6dB. Heuristic, not subjective listening.
- Subjective listening, device manual playback and Python/TS app regression
  suites — not run; no app code was changed. Media typecheck/QA are distinct.
- Final ZIP integrity test — passed, 188 entries, 208,214,319 bytes. Extracted
  that exact archive separately and rendered f525, f2775, f3990 and f7720 using
  the existing pinned dependencies/Chromium. All match the encoded samples within
  codec/resizing error (mean <0.72 of255). Initial strict pixel equality at f525
  failed on 84 pixels differing by one channel level; no visual/layout change
  was found, and f2775 is pixel-identical. This is recorded, not hidden.
  Fresh `npm ci` on another machine was not performed. `reports/reopen-smoke.json`
  refers to the exact final ZIP hash. The later outer checkpoint includes this
  extra verification; the ZIP contains its immediately preceding saved snapshot.

## Known problems / incomplete criteria

Full render, final delivery, source ZIP and encoded media/speech/frame checks are complete.
Packaging/reopen results are recorded in the project checkpoint. Human listening is required for subjective
voice/SFX/music balance. Official mentor dates, individual records and remaining
shared-feature credits remain unconfirmed and are labeled accordingly.

## Integration and continuation

Read `artifacts/proposal-film-rebuild/checkpoint.json`, then its README. Current
preview is `http://localhost:3010/BiteFilm`. Frozen local sources reopen without an
API key. Do not regenerate completed takes or change app behavior for screenshots.
Final files: `out/NTHU-BITE-Rebuild.mp4` and `out/NTHU-BITE-Rebuild-no-bgm.mp4`.
Editable source: `out/NTHU-BITE-Rebuild-editable.zip`; check `reports/package.json`.
Full render log: `reports/render-full.log`. Retain source takes and exact source
clock for future edits. If any picture/audio changes, rerun the relevant export
and QA steps before replacing these deliveries.

PR description is prepared in the media project. Media is ignored by git; source
ZIP is the transfer artifact. No commit, staging, push, merge or Issue Done action.

## Security / privacy

Only public proposal words and foley prompts went to the existing ElevenLabs free
account. Last saved safe quota: 7,842/10,000 used; extension disabled. No purchase
or overage change. No real-person clone or private image/location upload. Existing
credential was consumed through the previous env file without printing or copying
it. Archive allowlist excludes envs, credentials, node_modules and binaries.
