# SHARED-PROPOSAL-TEXT Handoff — Proposal presentation draft

**Owner:** Shared documentation; direct user assignment  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no PR opened;
no GitHub Issue supplied  
**Date:** 2026-10-29  
**Status:** Ready for Review  
**Owner scope / base commit:** New proposal and handoff only;
HEAD `46b1f797614ab04d966f4d207de28013ec5ea970`  
**Shared changes and approval:** User directly requested reading `proposal.png`
and drafting a proposal against its requirements. This authorizes this document
draft, not runtime/shared-contract changes or new product decisions.

## Summary

Read the supplied assignment image and prepared an English five-minute video
script for NTHU BITE. Included rubric coverage, three full-stack roles, individual
dated deliverables, mentor checkpoint evidence, MVP/extra distinction, acceptance
criteria and recording preparation. The slide assigns 5% of the course grade;
it provides no separate ten-point marking scale or guarantee of full marks.

## Changed files

- `docs/proposal/PROPOSAL.md` — script and presentation support material.
- `docs/handoffs/SHARED-PROPOSAL-TEXT.md` — actual scope, verification and PR draft.

## API / schema / shared-contract impact

None. No application, policy, dependency, database, environment or migration edits.
The existing mixed-task dirty workspace and current branch were preserved.
Intermediate schedule targets and optional extras are explicitly proposals for
team review. Unresolved product decisions remain unresolved.

## Actual tests and results

- Manual visual reading of `proposal.png` — completed; four criterion weights
  and the five-minute requirement transcribed and checked.
- Source review — completed; decisions, architecture, scope, roadmap, workflow,
  ownership, current implementation excerpts and recent meeting/report checked.
- Local `python3` documentation validation — passed: six script blocks, 612
  spoken words, all relative Markdown links resolve, final newlines and whitespace
  checked. At 125 words/minute the script is approximately 4 minutes 54 seconds
  before extra pauses; this is an estimate, not a timed rehearsal.
- The initial `python` validation command could not run because that executable
  is unavailable; rerunning the same check with `python3` passed.
- `git diff --check -- docs/proposal/PROPOSAL.md docs/handoffs/SHARED-PROPOSAL-TEXT.md` —
  exited successfully, but both files are untracked, so the explicit Python
  content checks above provide the new-file validation.
- Python/API tests, Ruff, client tests/typecheck/lint/build, migrations and manual
  application/device tests — not run; this task changes documentation only and
  claims no new runtime validation.
- Scope checker — not run: no single Food/Social/Together owner represents this
  shared documentation task, and the pre-existing workspace contains extensive
  mixed-owner changes. No alternative base or exemption was used to hide them.

## Known problems / incomplete criteria

- Real member names, mentor check-in dates and submission platform details were
  not supplied. A/B/C remain explicit role labels for replacement before recording.
- Five-minute duration requires a timed rehearsal with the actual speakers and
  visuals; a word estimate is not a recording-duration test.
- Native camera/GPS, two-device readiness and current completion percentage have
  not been verified in this task. No historical test totals are claimed as fresh.
- Student pain points are framed as assumptions to validate, not survey findings.
- Earlier source documents contain superseded relationship/manual-check-in
  examples. The proposal avoids those details and follows later current direction;
  no source policy was changed or OPEN decision silently resolved.

## Integration notes and human follow-up

Review the proposed targets and workload together, replace role labels, add
official mentor dates, rehearse the video, and attach actual demo evidence for
the chosen candidate. Confirm the Python grading metric with the TA. Preserve
the separation between core acceptance and optional pet/achievement discussions.
No commit, push, PR creation, merge or public deployment was requested/performed.

## Security/privacy notes

No private data accessed or included. Recording guidance requires synthetic
accounts/permitted images and hiding credentials, private content and precise
location. Normal GPS/camera requirements and labeled dorm-test provenance remain
distinct; no authorization behavior changed.

## Prepared PR description

**Title:** docs: draft NTHU BITE proposal against the five-minute video rubric

The proposal assignment requires a clear student problem, realistic MVP scope,
balanced individual responsibilities and an individual timeline. Add a spoken
script and dated A/B/C delivery table covering all four criteria, with explicit
core/extra boundaries, mentor evidence, acceptance gates and recording guidance.

The document follows current local-first architecture and policy, labels missing
member names/mentor dates, and makes no claim of current completion or guaranteed
marks. Changes are documentation only. Validation consists of image/source review
and local document checks; runtime and device tests were not run.
