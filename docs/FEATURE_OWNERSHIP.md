# File ownership and feature boundaries

Audit date: 2026-10-14. This organizes teamwork around existing code. The target layout below is a separately proposed refactor. Real names for A/B/C remain unassigned.

## Current file map

[ownership.json](ownership.json) drives the scope checker. Unmatched files are **shared**, not implicitly owned by whoever edits them. First matching rule wins. AGENTS.md files are always shared, including those inside feature directories.

| Owner | Current frontend | Backend and tests |
| --- | --- | --- |
| A / food | app/(tabs)/index.tsx, planner.tsx; DishCard, NutritionSummary | modules/food/; test_food, test_planner, test_daily_plans, test_import_catalog |
| B / social | app/login.tsx, (tabs)/profile.tsx, social.tsx; src/auth/; AvatarEditor, ConnectionsPanel | modules/auth/, modules/social/; test_auth, test_avatar, test_connections |
| C / together | app/(tabs)/together.tsx; MemoryAlbum, src/location.ts | modules/together/; test_social_together |
| Shared | app/_layout.tsx, (tabs)/_layout.tsx; src/api/client.ts/types.ts; tokens/ui/navigation/photo/avatar/composer; shared tests/e2e/config | core/, main.py, migrations/, conftest.py, schema/media/rate-limit/migration tests; scripts and contracts |

Ownership does not authorize unilateral contract changes. Auth belongs to B, but session policy affects everyone and still requires impact approval. `test_social_together.py` covers multiple modules: C coordinates audience/friendship expectation changes with B. Existing transport/session tests may be shared even when used by B; do not move or rewrite another owner's tests merely to pass.

Specifications/handoffs prefixed FOOD-, AUTH-/SOCIAL-/FRIENDS-, and TOGETHER- belong to the corresponding owner. Other historical specifications and aggregate documents default to shared. Create task-prefixed specs rather than having every AI edit a single large status file.

## Shared hotspots requiring coordination

| File/group | Conflict risk | Approach before extraction |
| --- | --- | --- |
| src/api/client.ts | All three add methods to one API object | Declare shared paths in the Issue, edit focused hunks, preserve signatures, involve affected reviewers |
| src/api/types.ts | All features consume these types | Keep changes compatible and update backend/client/tests together |
| src/components/ | Feature-specific and shared components coexist | Follow the file map, reuse UI primitives, do not independently modify tokens or duplicate components |
| main.py, core/, route layouts | Module registration, auth, CORS, global navigation | Integrator coordinates a separate shared task |
| migrations/versions/ | One head/schema across features | Agree ordering against latest main; avoid duplicate revisions or editing old migrations |
| API.md, SCHEMA.md, openapi.json | Cross-module contracts | Feature-focused hunks with implementation; export from the matching backend commit |
| PROGRESS/RESUME/checkpoints | Historical snapshots/generators used by multiple tasks | Use per-task handoffs; do not require every AI to update every dashboard |

Existing module interfaces: Social uses `food.interface`; Together uses `auth.interface` and `social.interface`. Preserve these dependency directions; do not import another feature's internal routers/repositories. Food currently imports User from auth.models for dependencies/type annotations. Record the coupling rather than changing it during cleanup or treating it as permission to query Auth tables.

## Proposed target code layout

Begin only after inventorying/committing ongoing work, selecting an integrated baseline, and obtaining leader/affected-owner approval for the High-impact refactor. Do not combine behavior changes, dependencies, API/database changes with file-moving PRs.

```text
apps/client/
  app/                         Preserve existing routes and layouts
    (tabs)/index.tsx            Thin route -> food/DiscoverScreen
    (tabs)/planner.tsx          Thin route -> food/PlannerScreen
    (tabs)/social.tsx           Thin route -> social/SocialScreen
    (tabs)/profile.tsx          Thin route -> accounts/ProfileScreen
    (tabs)/together.tsx         Thin route -> together/TogetherScreen
    login.tsx                  Thin route -> accounts/LoginScreen
  src/
    features/
      food/                    A: screens, components, API methods/types, hooks
      accounts/                B: login/profile/avatar and feature types
      social/                  B: feed/connections and feature types
      together/                C: sessions, memories, streak, location
    api/                       Shared transport/errors; compatible facade during migration
    auth/                      Stable app-wide provider/session/storage
    components/                Truly shared primitives after extraction
    hooks/                     Shared hooks only
backend/app/
  core/                        Shared infrastructure retained
  modules/{auth,food,social,together}/
                               Existing modules and interfaces retained
```

Do not create empty directories or add layers just to match a diagram. Split backend services when business logic warrants it; identical feature structures are not mandatory. Feature code continues to share auth, transport, tokens, and migration history.

Proposed sequence, each behavior-preserving with separate review:

1. **SHARED-BASELINE**: inventory worktrees/branches; reconcile Food/Auth/Social; identify a candidate commit; full regression + smoke; human review/merge selects the baseline.
2. **SHARED-API-SPLIT**: keep transport/errors/auth callbacks centralized; extract feature API methods/types and re-export through a compatible facade. Preserve public signatures, request paths, cancellation, expiry, tests; avoid circular imports.
3. **FOOD-EXTRACT**, **SOCIAL-EXTRACT**, **TOGETHER-EXTRACT**: sequentially extract owner screen logic/components, keeping routes as wrappers and tab/layout unchanged.
4. **SHARED-TEST-SPLIT** if needed: group tests without losing cases or cross-feature regression; review imports, e2e selectors, and commands.
5. Update ownership.json for real paths in the same approved PR. Remove facades only after all consumers migrate and compatibility is reviewed.

Acceptance: compatible old/new exports; unchanged API/schema/privacy; passing unit/API/client tests, type/lint/build; unchanged route smoke. Device/native acceptance remains separate from web builds.

## Practical independence

Independent work means editing your feature's UI/logic in your own clone/branch against stable contracts, not building three separate apps or unrelated databases. C's Memories still needs B's Auth/Friend. Fixtures/mocks are appropriate in tests; production authorization bypasses are not.

If a contract is missing, open a dependency Issue and agree shapes/errors/authorization first. You need not wait for the other feature's complete UI before implementing your own logic.

The scope checker detects accidental ownership violations; it is not a security sandbox. Human review, branch protection, and CI provide enforcement. Repo-wide AI can write any file permitted by its environment; AGENTS.md/CODEOWNERS alone cannot guarantee isolation.
