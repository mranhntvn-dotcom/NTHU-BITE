# Documentation map

All maintained project documentation and UI text use English. Read current rules
and source together; dated reports do not establish today's completion status.

## Start here

0. AI agents: [agent context](AGENT_CONTEXT.md) (code map, reading budget, skip list) and
   [handoff index](handoffs/INDEX.md).
1. [Run the app](RUNNING.md): canonical setup, startup, database and troubleshooting.
2. [Getting started](GETTING_STARTED.md): team access, clone and review workflow.
3. [Feature ownership](FEATURE_OWNERSHIP.md), [team workflow](../TEAM_WORKFLOW.md)
   and [agent rules](../AGENTS.md): boundaries and collaboration.
4. [Decisions](../DECISIONS.md), [product scope](../PRODUCT_SCOPE.md),
   [architecture](../ARCHITECTURE.md): agreed policy versus OPEN/future work.
5. [API](API.md), [schema](SCHEMA.md), [OpenAPI](openapi.json): current contracts;
   source expects0016. This says nothing about a saved database's actual revision.
6. [Design system](../DESIGN_SYSTEM.md) and [Club prototype](../design/prototypes/bite-directions/README.md):
   the selected composition and its current implementation direction.

## Current work and acceptance

- [BITE Vision](features/SHARED-BITE-VISION.md) (PROPOSED): photo food recognition plan,
  team plan and [photo guide](vision/PHOTO_GUIDE.md).

- [Avatar wardrobe v3](handoffs/SHARED-AVATAR-WARDROBE-V3.md): one shared body, 31 clothes, 16 hair
  styles, 34 accessories and v6 outfit codes; [contract](features/SHARED-AVATAR-WARDROBE-V3.md),
  [shared body](handoffs/SHARED-AVATAR-UNISEX.md), [2026-11-09 cleanup](maintenance/2026-11-09-cleanup.md).

- [Full-page banner Profile](handoffs/SHARED-PROFILE-BANNER.md): latest page,
  left/bottom navigation, actual totals, uploaded image/GIF/video and schema 0016.

- [Compact Profile](handoffs/SHARED-PROFILE-COMPACT.md): latest zoom-aware hero,
  right-side character, bio/achievements and simplified display controls.

- [Table/Profile cohesion](handoffs/SHARED-TABLE-PROFILE-COHESION.md): latest
  connected layouts, compact controls and menu/filter access; preserves the
  earlier Table/Profile contracts.

- [Table/Profile implementation](handoffs/SHARED-TABLE-PROFILE.md): current character
  preview, wardrobe, Table flows, schema 0015, runtime and verification evidence.

- [Club implementation](handoffs/SHARED-CLUB.md): actual local tests and explicit gaps.
- [Club refinement](handoffs/SHARED-CLUB-REFINEMENT.md): prototype fidelity,
  GSAP, linked microflows and cleanup; use its handoff for current results.
- [Run handoff](handoffs/RUN-APP.md): actual runtime paths, preview versus original data.
- [Verification](VERIFICATION.md), [manual tests](MANUAL_TESTS.md),
  [security/demo requirements](../QUALITY_SECURITY_DEMO.md): checks and limits.
- [Data/provenance](DATA.md), [catalog template](data/food-catalog.template.json),
  [demo catalog](data/demo-catalog.json): never confuse illustrative menus with facts.
- [Roadmap](ROADMAP.md): milestones24November and27December; no current percentage assumed.

## Specialized documents

`features/` holds versioned feature contracts. Later explicit decisions supersede
older appearance/policy examples; retain implementation history and migration rules.
[Product description](APP_DESCRIPTION.md) is an orientation, not another authority
for conflicting contracts. [Product strategy](PRODUCT_STRATEGY.md) contains proposals,
not automatic approval for every feature. Proposal media/meeting files are authored
coursework deliverables, not disposable application source. All proposal material
(plans, guides, `proposal.png`, per-person speaking scripts) is in [proposal/](proposal/PROPOSAL.md);
implementation plans are in `plans/`.

## History and generated records

`handoffs/` preserves per-task implementation/test evidence. `archive/prs/` and
`archive/reports/` preserve older PR drafts/status/run snapshots. `PROGRESS.md`,
`RESUME.md` and `checkpoints*` belong to the historical checkpoint generator; they
may show old failures, old counts or superseded policy. Start with the current
handoff instead of treating these records as a second status dashboard.

[Cleanup audit](REPOSITORY_CLEANUP.md) identifies removed generated output, repaired
links, retained evidence and actual size reduction. No ownership policy, migration,
private database/media, environment, lockfile or authored proposal was deleted.
