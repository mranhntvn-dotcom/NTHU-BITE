# SHARED-PROPOSAL-VIDEO-SHOTCRAFT Handoff — Shotcraft proposal guide

**Owner:** Shared documentation; direct user assignment

**AI agent used:** Codex

**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no PR
opened; no GitHub Issue supplied; task reference is a local documentation label

**Date:** 2026-10-29

**Status:** Ready for Review

**Owner scope / base commit:** Two new documentation files only;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`

**Shared changes and approval:** The user directly requested researching
video-shotcraft and preparing a proposal-video guide, retaining the promo format
and English video language. This authorizes guidance, not application changes
or actual video production/publication.

## Summary

Added an English companion guide translating the installed video-shotcraft
workflow into the existing five-minute NTHU BITE proposal. Preserves the 12 scenes
and three real-member clips, compares the three production modes, recommends
custom autonomous production, and supplies exact recipe/style/demo references,
capture instructions, English requirements, isolated-project setup, rendering
examples, audio guidance, independent video review and editable delivery steps.

The existing proposal and production-plan drafts are preserved. Actual app source
shows explicit Discover submission and mutual-Like matching; the guide prevents
screenshot animation from being misrepresented as runtime evidence. The assessed
individual timeline remains stable and readable.

## Changed files

- `docs/proposal/PROPOSAL-VIDEO-SHOTCRAFT.md` — production instructions, scene frame map,
  preparation checklist and a copyable future production prompt.
- `docs/handoffs/SHARED-PROPOSAL-VIDEO-SHOTCRAFT.md` — scope, checks, limitations
  and prepared PR description.

## API / schema / shared-contract impact

None. No application, dependency, lockfile, database, media, navigation, auth,
design-token or policy changes. No branch switch, stash, reset, staging, commit,
push, merge, publication or upload. Existing mixed-owner dirty work is preserved.
The guide proposes a separate video workspace; it does not create one.

## Actual tests and results

- Read-only source review — completed: root rules, decisions, architecture,
  workflow/ownership, proposal slide/documents/handoffs, roadmap, current design
  tokens and Discover/Planner/Together/ranking source; installed skill workflow,
  candidate recipes/demos, capture and workbench/audio/review guidance.
- Official Remotion documentation — checked for initializer, video embedding,
  volume, still/render CLI and JSON props. These are research results, not
  successful production-command runs.
- Local document validation — passed: 12 contiguous scene intervals total
  9,000 frames / 300 seconds at 30 fps; three face clips total 1,800 frames /
  60 seconds; intervals agree with the existing production plan; local relative
  links resolve; candidate Gallery names/style keys and exact recipe/demo paths
  exist; final newlines and trailing whitespace checked.
- `git diff --no-index --check /dev/null <file>` — no whitespace diagnostics
  for either new document. Exit status 1 denotes the new-file difference;
  the validator accepts it only with empty stdout/stderr, explicitly checking
  untracked content rather than assuming an empty tracked diff validates it.
- Tool discovery — `node` and `npm` found; standalone `ffmpeg` and `ffprobe`
  not found on PATH. No package/browser install, binary-helper check or render
  benchmark performed.
- App/server tests, client typecheck/lint/build, migrations and native-device
  checks — not run; documentation-only scope with no runtime acceptance claim.
- Capture, Gallery video playback comparison, narration/face recording, video
  generation/rendering, audio/duration/export validation, workbench parity,
  independent film review and submission — not run; no film was created.
- Owner scope checker — not run: this is shared documentation with no single
  Food/Social/Together owner in an extensively dirty mixed-owner workspace.
  No misleading alternative base or shared-file exemption was used.

## Known problems / incomplete criteria

- Future production mode remains a recommendation until the user selects it;
  the copyable execution prompt explicitly selects autonomous free creation.
- Names, permitted recordings, narrator/editor/submitter, mentor dates, official
  upload constraints and rehearsed footage remain required production inputs.
- Candidate recipe source was read; no claim is made that its Gallery video
  motion was viewed or reproduced. Some demos need fixture/layout adaptation
  and brand replacement before use.
- The 9,000-frame structure is nominal; actual exported container/audio duration
  and the official limit must be checked before submission.
- Some bundled legacy audio entries have incomplete source provenance. Use
  individually documented permitted assets or omit them; no blanket reuse claim.

## Integration notes and next agent instructions

Use the guide beside `docs/proposal/PROPOSAL-VIDEO-PLAN.md`, which remains the English
narration source. On production assignment, read the skill again as needed,
resolve essential asset inputs, prepare a separate video project and establish
a safe demo candidate. Preserve saved data and all unrelated source changes.
Follow the chosen mode; do not repeat approvals for already fixed format/language.
The skill requires a clean-context independent agent review of the future film,
not an independent review agent for this documentation task.

## Security/privacy notes

No private media, credentials, environment values, DB contents or precise
locations were read/exported. The guide distinguishes local demo portrait use
from permission to include those portraits in a submitted video, uses synthetic
English data and retains explicit consent/privacy labels. External AI narration
is optional; no external processing of faces or voices was performed.

## Prepared PR description

**Title:** docs: guide the NTHU BITE proposal video with video-shotcraft

The proposal already has a five-minute promo-style script but needs a concrete
Shotcraft workflow. Add a companion guide covering production-mode tradeoffs,
12-scene frame timing, exact recipe/demo candidates, real app captures, English
speech/captions, isolated Remotion setup, sound, rendering, independent review
and editable hand-in. Preserve the existing script and all application work.

Validation covers document structure, scene timings, local links and Gallery
source references. No footage or video was produced; app/device tests, renders,
media QA and workbench parity were not run. Missing production inputs and local
FFmpeg-tool availability are explicitly recorded.
