# Fix Discover selections changing after rejected price filters

Entering an invalid price draft and clicking a sort/category previously changed
the selected control while retaining the old dish results. Commit the selected
category/sort only after price validation succeeds, including All and category
toggle-off. Valid filtering and pagination reset behavior are preserved.

Validation: 24 Food tests, 127 full backend tests, 40 frontend tests,
Ruff/typecheck/lint/web export; 24 invalid-input browser scenarios plus all 24
Discover baseline groups at 320/390/1024. Existing M1 changes and accepted Social
source/evidence preserved. Codex implemented only this six-add/five-remove fix
under the Product Owner's temporary exception while AGY quota was exhausted.

No API, schema, dependency or protected-feature change. Broader Food M2A acceptance
remains pending. See [handoff](../../handoffs/FOOD-M2A-DRAFT-FIX-001.md).
