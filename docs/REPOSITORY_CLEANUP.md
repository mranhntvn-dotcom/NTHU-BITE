# Repository cleanup audit - 2026-10-14

## Current cleanup — 2026-11-08

The leader explicitly requested a whole-tree/docs cleanup while restoring Club.
An inventory scanned209 documentation files, including source/checkpoint records;
there were no byte-identical document duplicates. The earlier42 broken Markdown
file references were repaired. Current setup and product guides were consolidated;
the old run/product narratives are dated archives with repaired relative links.
The additional archived links were also repaired. The audit does not claim every
external URL, anchor fragment or binary document's statements were verified.

Removed538.27MiB across26 disposable pytest-fixture/cache trees. Fixture deletion
required recognizable test_* children, not just a plausible directory name.
Exact removed paths, byte counts and reasons are in
[the cleanup manifest](maintenance/2026-11-08-cleanup-manifest.json).
The maintained [documentation audit](maintenance/2026-11-08-docs-audit.json)
records file-link checks. No global Git clean/reset or history rewriting occurred.

The original database/private media, active Club preview, backups, worktrees,
environments, dependencies, skills, migrations, lockfiles, authored proposal/media
sources and final deliverables were retained. Large proposal artifacts contain
custom scripts/authored deliverables and were not inferred disposable. Installed
skills are passive files; deleting them would not itself establish lower usage.
The user instead requested skipping costly workflow invocations, which is now the
working approach. Only narrow shared/runtime additions for fonts and GSAP were made.

Canonical entry points are README → docs/README → docs/RUNNING. WORKFLOW is a short
pointer to TEAM_WORKFLOW instead of a competing guide. APP_DESCRIPTION now has a
compact current journey map; old checkpoint/verification documents are explicitly
historical. Agent rules and ownership policy were not weakened or reclassified.
Earlier findings below are historical context, not current completion assertions.


Direct task: TEAMWORK-SETUP. Scope: source tree hygiene, documentation, and three-person/three-AI workflow. No business logic, API, schema, or real-data changes. This is a historical audit; later publication records describe subsequent commits/cleanup.

## Findings and actions

| Item | Finding | Action at audit time |
| --- | --- | --- |
| Tracked .cache/ | 3,769 files, approximately 647.69MiB in the working tree; npm/pip cache and run logs | `git rm --cached` removed index entries while retaining local files; ignore rule already existed |
| README claimed no implementation | Inconsistent with existing code; docs links pointed to root documents incorrectly | Rewrote entry point and corrected AGENTS startup paths |
| docs/README claimed schema 0004 and no daily plans | Older than source 0006 | Replaced index, distinguishing source from runtime verification |
| handoffs/ and docs/handoffs/ | Two locations could misdirect agents | docs/handoffs/ canonical; root handoffs/README compatibility pointer |
| PR drafts, checkpoints, progress snapshots | Scattered/stale but retain evidence and script-used paths | Preserved history, classified in index; not multiple release-status sources |
| Central API client/types | Concurrent API additions cause conflicts | Shared file map, scope gate, separate extraction plan |
| Mixed private/shared components | Owners unclear | File-level current map and proposed feature extraction |
| No actual CI/CODEOWNERS | Earlier workflow mentioned them as goals | Explicitly recorded as unimplemented, pending usernames and separate setup/review |

Cache removal was **staged deletion**, not yet committed at this audit. A committed/merged source snapshot excludes cache while local files remain. It **does not remove cache from Git history** or guarantee full clones immediately shrink by 648MiB. No history rewriting, force push, or shared-repository garbage collection was performed.

## Retained items are not clutter

- package-lock.json and requirements.txt reproduce environments; do not delete them for tidiness.
- Migrations/tests retain schema history, data preservation, and regression evidence.
- __init__.py, pyproject.toml, alembic.ini, Expo/TS/lint configuration serve technical purposes.
- .env.example, catalog template/DEMO support onboarding and testing.
- docs/openapi.json is exported from backend contracts; keep aligned with API/types rather than hand-editing.
- .venv/node_modules/.cache are reproducible ignored local tool state; deleting them physically is unnecessary for clean source. Do not delete .local, which contains worktrees/backups.
- Databases, media, credentials are local/private, not source; do not delete them to reset the app.
- AGENTS/skills support AI workflows, are not app runtime, and should not be deleted because another teammate uses a different assistant. Do not share AI installation caches.

## Work not performed in this task

1. No bulk moves of docs/handoffs/checkpoints/PR drafts: scripts/links depend on paths. A docs/archive task needs reference scans, generator/test/link updates, and old-to-new mapping.
2. No consolidation into a single README: owners need separate specifications/contracts/test evidence. A clear index reduces reading without losing history.
3. No runtime refactor in a mixed dirty workspace. Establish a baseline and follow FEATURE_OWNERSHIP's reviewed extraction sequence.
4. No deletion based on filenames alone. Check imports, dynamic routes, scripts/tests, build/test evidence before a removal PR.
5. No silent contract reconciliation. API.md still had a no-daily-plan-endpoint claim; SCHEMA.md daily_plans names/fields differed from DDL. Food + integrator must reconcile source/approvals in a separate contract task.
6. Passing gates on an old branch do not establish integration status for a newer workspace.

## Handoff of a clean source tree

Leader/owners inventory current diffs and separate Food/Auth/Social/Shared into reviewable commits/PRs, without indiscriminate add-all or combined stash/reset. Review the baseline, run full regression/smoke, and have a human merge into main. All three clone/pull the same baseline, use short task branches and separate env/databases, and write task handoffs.

Select TEAMWORK-SETUP changes by exact path rather than including unfinished business changes in the PR. Cache deletions were separately staged; inspect the index before committing.
