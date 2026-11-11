# Adopt Instagram-style monochrome UI and remove green

The previous green theme conflicted with the leader's revised visual preference.
All tabs now share white/black surfaces, compact controls, gray separators and
square photo grids. Social uses an edge-to-edge feed; Profile shows actual own
photos; wide web layouts use a 220px sidebar and smaller screens a bottom bar.

The same routes, API/schema, authentication and private photo audiences remain.
No dependency or fabricated social interaction was added. The latest design
decision supersedes the earlier green pastel requirement.

Validation: 37 Node tests, TypeScript, ESLint, cache-clean web/test exports,
API-URL bundle checks and Edge single-account review at 320/390/1280px passed.
The expanded multi-account gate remains unverified after network denial; phones
and Python product tests were not run for this visual change. See
[UI-INSTAGRAM handoff](../../handoffs/UI-INSTAGRAM.md) for exact limits and corrections.
