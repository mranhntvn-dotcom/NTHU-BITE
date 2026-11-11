# Client ownership rules

All app interface text and maintained documentation must be in English, including
accessibility labels, validation/errors, permission prompts and empty states.
Preserve user-generated content and verified proper names.

Read root AGENTS.md and docs/FEATURE_OWNERSHIP.md. A owns Discover/Planner; B
owns login/Profile/Social and auth feature logic; C owns Together/Memories.
Use docs/ownership.json for exact current paths. Do not infer ownership from
the active tab or assume every file in src/components belongs to your feature.

Layouts, shared tokens/primitives, API transport/types, configuration, shared
tests/e2e and dependency/lockfiles require coordination. Auth session policy is
cross-feature even inside B's scope. Preserve server authority and image access.
Do not import another screen's internals, add a second auth provider or copy UI
primitives. Run applicable tests, typecheck/lint and manual flow after UI changes.

src/features is a proposed extraction, not an existing architecture to assume.
Do not move routes/exports as part of an unrelated task. Keep current public
API signatures until the separately reviewed extraction plan is approved.
