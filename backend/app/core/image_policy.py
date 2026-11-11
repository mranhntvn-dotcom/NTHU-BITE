"""Shared byte limits for private image uploads (decimal MB)."""

MAX_IMAGE_BYTES = 5_000_000
MAX_IMAGE_BASE64_CHARS = 4 * ((MAX_IMAGE_BYTES + 2) // 3)
MAX_IMAGE_REQUEST_BYTES = 7_000_000

# Profile banners (photo/GIF/video originals) get a larger, route-specific budget.
BANNER_MAX_BYTES = 10_000_000
BANNER_BASE64_CHARS = 4 * ((BANNER_MAX_BYTES + 2) // 3)
BANNER_REQUEST_BYTES = 14_000_000
BANNER_PATH = "/api/v1/club/banner"
