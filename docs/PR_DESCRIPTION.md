## Complete the approved private MVP feature slice

The existing branch had private Social source and a v2 migration but the API still
required v1; Social/Together tabs were unavailable. This change connects private
photo posts, two-person meal invitation/accept/cancel/confirmation, server streak
and recovery credit, and participant-only append-only memories to the Expo client.

Shared pastel tokens/icons and primary/destructive/focus states improve the five
tabs. Discover gains collapsible/resettable filters and dish-linked posting;
Profile links to posts/history. A shared icon component handles failed local font
fetches with simple fallback marks while tab labels remain usable. Explicit synthetic data includes two [DEMO]
venues and eight dishes without campus/nutrition claims.

Additive 0002/0003 migrations preserve the original Auth/Food rows. Photos are
decoded/re-encoded, size/pixel-bounded and privately authorized. Server clock and
SQLite write serialization prevent unilateral/duplicate credit and enforce
Taiwan-day/month streak rules. GPS coordinates stay transient and are swept.

Validation: see docs/VERIFICATION.md and docs/checkpoints/MVP-COMPLETION.json.
Core Edge workflows passed with three synthetic accounts and disposable real API.
Later expanded browser attempts hit ERR_NETWORK_ACCESS_DENIED; Windows asyncio
socket creation failed intermittently then passed on rerun. These attempts are
documented. Native GPS adapter/device/release checks remain outstanding.

No broader Social sharing, memory edit/delete or admin role is enabled. No push,
merge, deployment, history rewriting or Issue Done action was performed.
Human feature-owner review remains required. Handoff: docs/handoffs/MVP-COMPLETION.md.
