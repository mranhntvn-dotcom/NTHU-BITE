# Compact character Profile — 2026-11-08

Direct follow-up: the supplied screenshot shows the character consuming too much
vertical space when browser zoom reduces the CSS viewport. Keep the character on
the right, put bio and actual achievements directly below identity on the left,
and shrink character height with available width and height. Remove Currently
wearing and Drag to rotate from the main Profile. Keep Wardrobe.

The existing character display controls rotate or switch to a local still image.
Move the main Profile trigger to its options menu. Retain accessible rotation,
loading/failure feedback and model attribution inside display options. Preserve
wardrobe preview/save/cancel and private activity/preview rules.

Scope: Profile, optional avatar presentation props, browser checks and task docs.
Use existing stats/badges; do not invent achievements or new APIs. Keep the mixed
workspace, original DB, dependencies and rendering authority. Verify types/lint,
client tests, narrow/short/zoom-equivalent CSS viewports, model bounds, menu access,
wardrobe and fallback. Record actual checks and unrun checks in the task handoff.

Future direction only: Wardrobe should evolve toward a Roblox-like avatar editor
with category browsing and direct character preview. This assignment keeps the
current example palette/pose editor; no new clothing assets or economy is implied.
