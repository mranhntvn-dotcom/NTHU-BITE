# Make Profile full-page and add local uploaded banners

Replace the green member card with a top-aligned page, larger avatar, actual
social totals and an uploaded banner fading through the display-name area.
Wide navigation becomes a left rail and narrow/zoom-reduced layouts use bottom
navigation with the same routes and unread state.

Add explicit photo/GIF/MP4/WebM preview/save/cancel/remove. Python normalizes
bounded local animations to silent H.264 plus JPEG poster, checks ownership and
revisions, protects versioned media and retires old files. Reduced motion,
background/offscreen pause and static fallback are supported. The temporary
character/wardrobe remains; real personal models/uniform assets are deferred.

Additive schema 0016 and coordinated media/API/dependency/config changes preserve
all original data. The running preview uses an upgraded copy and keeps rollback
copies. No cloud or paid provider is required.

Validation: 292 backend, 63 client, 34 script tests (3 Windows skips), type/lint/
scoped Ruff, web/Android exports, 6 banner + 8 Table/Profile + 8 Club browser gates
and live Metro/TCP checks. Device acceptance and TA grading definition remain open.
Evidence/risks: [handoff](../../handoffs/SHARED-PROFILE-BANNER.md). The mixed tree needs
reviewed feature separation before merge; no review bypass is implied.
