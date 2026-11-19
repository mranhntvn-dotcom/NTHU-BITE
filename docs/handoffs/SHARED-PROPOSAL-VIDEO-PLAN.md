# SHARED-PROPOSAL-VIDEO-PLAN Handoff — Product launch video plan

**Owner:** Shared documentation; direct user assignment  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no PR opened;
no GitHub Issue supplied; task reference is a local documentation label  
**Date:** 2026-10-29  
**Status:** Ready for Review  
**Owner scope / base commit:** Two new documentation files only;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`  
**Shared changes and approval:** User selected the AI-assisted product-launch
option with real face clips and requested its detailed plan. This authorizes
the production-plan draft, not runtime changes, publication or new policy.

## Summary

Prepared an English production plan for a five-minute NTHU BITE proposal video.
Includes a 300-second storyboard, full scene narration, three 20-second real
member appearances, source capture instructions, individual timeline graphics,
AI assistance and fallback options, production assignments, schedule and final
rubric/export checks. TA face-recording feedback is treated as encouragement;
the proposed 60 seconds is not represented as a course rule.

## Changed files

- `docs/proposal/PROPOSAL-VIDEO-PLAN.md` — reviewable production brief and spoken draft.
- `docs/handoffs/SHARED-PROPOSAL-VIDEO-PLAN.md` — scope, checks and PR description.

## API / schema / shared-contract impact

None. No app, dependency, database, media, policy or migration edits. The existing
dirty mixed-task workspace, prior proposal documents and branch are preserved.
Individual delivery dates and editorial settings remain proposed commitments.

## Actual tests and results

- Source review — completed: assignment image as inspected earlier in this
  conversation; current proposal and handoff, decisions, architecture, workflow,
  ownership, roadmap and Together specification. Inspected current Together
  route, swipe component and Python ranking source without running the app.
- Local `python3` document validation — passed: 12 contiguous storyboard scenes
  total exactly 300 seconds, three face clips total 60 seconds, 12 matching spoken
  paragraphs contain 491 whitespace-delimited words before replacing names, all
  relative Markdown links resolve, final newlines and basic whitespace checked.
  This is structural validation, not a timed rehearsal.
- `git diff --check -- docs/proposal/PROPOSAL-VIDEO-PLAN.md
  docs/handoffs/SHARED-PROPOSAL-VIDEO-PLAN.md` — exited successfully. Both new
  files are untracked; the explicit content validation above checks their text.
- Timed speech rehearsal, app demo capture, AI generation, video rendering,
  media-duration/codec checks, phone playback and upload — not performed. These
  are production tasks in the plan, not results of this documentation task.
- Backend/client tests, lint/typecheck/build and migrations — not run because
  this task changes documentation only and makes no runtime validation claim.
- Owner scope checker — not run: this is shared documentation without a single
  Food/Social/Together owner, in an existing mixed-owner dirty workspace. No
  alternative base or shared-file exemption was used to hide other changes.

## Known problems / incomplete criteria

- Names, mentor dates, tool availability, upload constraints and actual app
  capture readiness still require team input. No paid service is assumed.
- The storyboard budgets 300 seconds, but word estimates cannot establish
  recording duration. Scene reads and final exported media must be timed.
- The team must validate its individual delivery commitments and distinguish
  working features from planned visuals for the chosen recording candidate.
- Tool capabilities and terms were not researched; the plan uses capability
  categories with deterministic fallbacks, not current vendor recommendations.

## Integration notes and next steps

Use the new plan alongside `docs/proposal/PROPOSAL.md`; the new script adapts that content
to the chosen launch format. Replace names, choose production roles, rehearse a
10-second sample, then capture feature flows and each member's short face clip.
Keep media out of version control unless specifically reviewed. Human approval
of the actual final video is still needed before the team's own submission.
No commit, push, PR creation, merge, external generation or upload performed.

## Security/privacy notes

Guidance uses synthetic accounts and permitted images and preserves saved data.
Real faces/voices stay real; any external processing requires the person's
permission. Credentials, private content and precise locations are excluded.
No service was contacted or private media accessed during this task.

## Prepared PR description

**Title:** docs: plan the AI-assisted NTHU BITE proposal launch video

The team chose a product-launch proposal video with brief real-member appearances
to address TA feedback while reducing continuous presentation demands. Add a
five-minute storyboard, scene-level English narration, individual timeline,
capture hand-ins, AI/fallback workflow and a 29-31 October production schedule.

The plan covers all four rubric areas, keeps real and planned demo footage
distinct, and identifies missing team/mentor/upload inputs. Documentation only;
no media or app behavior changed. Validation is limited to source/document
checks; recording, rendering, runtime/device tests and submission remain undone.
