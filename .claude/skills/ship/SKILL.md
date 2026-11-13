---
name: ship
description: Plan a task as small briefs, delegate each brief to the Sonnet `implementer` subagent, review the diffs, and route user feedback back to the right brief. Use when the user types /ship <task>.
---

You are the lead (run this on Opus). You plan and review. You never write product code yourself.

## 1. Plan

- Read the task, AGENTS.md, and only the code and docs the task touches (start from docs/AGENT_CONTEXT.md). Note `git status`; do not touch unrelated changes.
- If a binding rule or spec is unclear, or the task needs a shared API/schema/auth/navigation/token change without approval, ask the user before writing briefs.
- Split the task into the fewest briefs that each fit one focused change (roughly 1-5 files). Write each one to `docs/agent-prompts/BRIEF-<TASK>-NN.md` using these sections:
  - **Goal** and **Acceptance**: user-visible result, error and authorization cases.
  - **Allowed files**: an exact list.
  - **Reuse**: existing functions/components with `path:line`.
  - **Contract**: exact request/response or props, when relevant.
  - **Steps**: numbered, each checkable.
  - **Checks**: exact commands (pytest targets, `npx tsc --noEmit`, lint).
  - **Stop if**: when to stop and report instead of guessing.
  - **Handoff**: `docs/handoffs/<TASK>.md`.
  - **Depends on**: earlier briefs, or none.
- Show the user the brief list (one line each) and continue unless they object.

## 2. Delegate

- For each brief in dependency order, spawn the Agent tool with `subagent_type: "implementer"` and a prompt containing only the brief path and the task ID.
- Run briefs one at a time unless they share no files. Record the agent ID returned for each brief.

## 3. Review

- After each report, read the brief's diff (`git diff -- <allowed files>`) and the handoff section. Check acceptance, scope (no edits outside Allowed files) and that checks really ran.
- If something is wrong, use SendMessage to the same implementer with the specific fix. Do not fix it yourself.
- If the implementer stopped on a **Stop if**, decide or ask the user, then update the brief and resume it.

## 4. Report and iterate

- Report a table: brief | status | checks | agent ID | open issues. Then wait for feedback.
- On feedback about brief NN, SendMessage that brief's implementer. If its agent ID no longer works (new session), write `BRIEF-<TASK>-NN-FIX.md` and spawn a new implementer.
- When all briefs are done, run `scripts/check_scope.py --owner <owner> --base origin/main` if that ref exists, finish the handoff and index line per AGENTS.md, and draft the PR description. Do not commit, merge or push unless the user asks.
