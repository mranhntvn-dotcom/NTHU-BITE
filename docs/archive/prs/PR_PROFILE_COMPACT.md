# Keep Profile compact when zoom reduces the viewport

Keep the character on the right and place bio and earned achievements below
identity on the left. Size the character using available width and viewport
height, instead of switching the whole hero into a long vertical stack.

Remove Currently wearing and Drag to rotate from the hero, preserve Wardrobe,
and move the main display-controls trigger into Profile options. Existing outfit
persistence, static fallback, attribution and private preview rules are retained.
The Roblox-like editor is a recorded future direction.

Validation: 63 client tests, TypeScript/ESLint, web/Android exports, eight browser
gates in reduced/normal motion, 100–200% equivalent CSS viewports, 320/390 px
phones and live Metro/TCP checks. Physical native rendering remains untested.

No API/schema/dependency change. Actual verification, data preservation, Python
measurement and limitations: [handoff](../../handoffs/SHARED-PROFILE-COMPACT.md).
The existing mixed working tree needs normal reviewed feature separation.
