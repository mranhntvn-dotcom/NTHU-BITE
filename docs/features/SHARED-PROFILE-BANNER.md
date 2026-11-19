> Superseded by the [2026-11-12 leader decision](../../DECISIONS.md#web-feedback-round-boxes-feed-table-privacy-friends-dating-and-banner--2026-11-12): this feature is removed; existing data is preserved.

# Full-page Profile, responsive rail and uploaded banner — 2026-11-08

The leader directly requests a Profile flush with the top and full page rather
than a rounded green box; use the app background throughout. Wide web navigation
moves to the left and switches to bottom navigation when zoom/narrowing reduces
the CSS viewport. Preserve the five route identities and unread behavior.

Use a larger avatar and actual follower/following/received-like totals. Banner
starts at the page top and fades into the background across the display-name
area. The explicit requested functional gradient supersedes the earlier rule
against decorative gradients for this banner. Keep the model/right-side Wardrobe
and the compact/private controls already approved.

The leader selects uploaded photos, GIFs or videos. Add a local owner-controlled
banner with preview/save/cancel/remove, revision conflict checks, static poster
fallback and muted looping playback. Bound input to 5 MiB and animation to 15s;
normalize dynamic media locally to H.264 MP4 without audio/metadata, use a JPEG
poster and reject malformed/oversized/unsupported input. No remote media URL,
cloud provider or automatic publishing from file selection. Banner visibility
uses existing profile permissions; replaced versions become unavailable.

Coordinate additive schema 0016 and /club presentation routes, Social's summary
interface, protected media transport and optional media props. Add SDK-compatible
Expo gradient/video/filesystem adapters and portable imageio-ffmpeg for local
normalization. These support the explicitly assigned upload/playback feature;
no new account, paid service or secret is needed. Original saved DB/media and
previous previews remain intact; upgrade only a fresh private preview copy.

Verification: media normalization/limits/cleanup, optimistic revisions, profile
privacy and real summary data; types/lint/client tests, web/native exports,
sidebar/bottom layout, banner save/reload/failure/reduced motion, original-data
preservation, Python source inventory, handoff and PR draft. Preserve mixed work
and do not merge/push or invent an Issue. No additional agents/long skill workflow.
