# SHARED-PROPOSAL-PROMO-MOTION-PLAN Handoff

**Owner:** Shared proposal media; direct user planning assignment  
**AI agent used:** Codex; HyperFrames, GSAP core/timeline, installed iArt infographic/lower-third/caption and ElevenLabs TTS/SFX guidance  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no supplied Issue or created PR  
**Date:** 2026-10-31  
**Status:** Ready for Review — production proposal only

**Owner scope / base commit:** Two new Markdown files: this handoff and
`docs/proposal/PROPOSAL-PROMO-MOTION-PLAN.md`. HEAD
`46b1f797614ab04d966f4d207de28013ec5ea970`; scope reference `origin/main`
`2ff1ee404043447685448eb9946331c8c1effb26`.
**Shared changes and approval:** Direct request authorizes detailed promo planning
from Proposal Example.pdf/proposal.png using HyperFrames, GSAP, iArt and ElevenLabs.
No application contracts or ownership policy changed. Existing mixed dirty work,
prior plans, media and checkpoint were preserved; no branch switch/stash/reset.

## Summary

Prepared a recommended lunch-break story and two distinct alternatives, a
12-scene five-minute storyboard mapped to all four course criteria, six major
motion sequences, precise real-app capture choreography, English narration,
audio/caption direction, named deliverables, individual timeline, production
structure, acceptance gates and factual gaps.

The method uses native HyperFrames compositions and paused GSAP timelines.
Installed iArt principles are translated into that runtime; no Remotion renderer
or new cloud integration is added. ElevenLabs generation is planned, not executed.

## Changed files

- `docs/proposal/PROPOSAL-PROMO-MOTION-PLAN.md` — complete production proposal.
- `docs/handoffs/SHARED-PROPOSAL-PROMO-MOTION-PLAN.md` — scope, evidence and follow-up.

## API / schema / shared-contract impact

None. No app code, shared API/schema/auth/navigation/tokens/build configuration,
database, ownership rules or dependencies changed. Proposed isolated media
directory has not been created. This is a planning assignment, not a rendered film.

## Actual checks and results

- Read proposal.png visually and extracted all Proposal Example.pdf pages with
  `pdftotext -layout`; confirmed What/Why/How/Vision, MVP/extras, responsibilities
  and separate individual timelines.
- Read project rules, decisions, architecture/workflow/ownership sections,
  prior media brief/handoffs, selected existing app source and color tokens;
  inspected an actual prior full-screen Discover image and V2 notes.
- Python document validation — passed: 12 contiguous slots, matching time/frame
  boundaries, exactly 300 seconds and 9,000 frames; all relative links resolve.
- Narration word/rate check — passed after shortening S07/S09: 548 words across
  12 takes; maximum scene-average rate 122 words/minute including holds.
  A calculated word budget does not prove audio fit.
- `python3 scripts/check_scope.py --owner food --base origin/main` — FAILED:
  4,531 changed paths across the existing mixed/shared workspace. This task is
  shared media planning, not an exclusive food feature. No approval exemptions,
  changed base, ownership edits or deletion of existing work used to bypass it.
- Application Python/TS suites, current app execution/capture, HyperFrames
  lint/snapshot/render, audio generation/listening and native-device testing —
  NOT RUN; no implementation or media changes requiring them were made.

## Known problems / incomplete criteria

No new video, styleframes, preview, narration or sound assets were produced.
Creative direction A is recommended, not user-selected. “iArt” is interpreted
from the previous handoff as installed skills; a different service requires its
identity. Current ElevenLabs quota/access has not been verified or consumed.

Presentation roles in the latest brief conflict with generic repository ownership.
Keep the supplied named Food/Planner, Social-only and Profile credits; confirm
Accounts/Together credits and actual balanced work before final submission.
Official mentor dates, progress evidence, individual commitments, portal limits,
media permissions and subjective soundtrack choice remain pending.

## Integration notes and next instructions

Read the new plan before starting production. Work in the proposed separate media
directory; inspect actual current artifacts rather than treating old handoffs as
proof of available files/completed V2 rendering. Verify exact current app flows
in disposable synthetic data before capturing or claiming they work.

Start with three static styleframes and a short Planner motion/audio proof. Use
the HyperFrames skill's applicable preview/render gate, keep one timing source,
and report actual source/encoded-frame/audio checks. Do not fix unrelated product
behavior or fabricate successful interactions for the film.

## Security/privacy notes

No keys, private DB, personal photos, precise locations or account data accessed
for generation. Browsing checked official technical documentation only. No
generation/service onboarding, purchase, upload, push, merge or course submission.
Future capture uses disposable synthetic accounts and permitted photos; packaging
must exclude credentials, private data and dependencies.

## Prepared PR description

**Title:** docs: plan a motion-led NTHU BITE proposal promo

Add a five-minute HyperFrames/GSAP production proposal grounded in the supplied
course rubric and proposal example. Define the real app demonstrations, six major
motion sequences, English narration, ElevenLabs audio plan, individual delivery
calendar and outstanding team-credit/evidence requirements.

Validation: contiguous 9,000-frame storyboard and relative links checked; narration
word budget inspected. Global scope check fails on the pre-existing mixed branch;
application suites and media rendering were not run for this documentation task.
