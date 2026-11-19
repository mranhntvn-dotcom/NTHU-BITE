"""Shared byte limits for private image uploads (decimal MB)."""

MAX_IMAGE_BYTES = 5_000_000
MAX_IMAGE_BASE64_CHARS = 4 * ((MAX_IMAGE_BYTES + 2) // 3)
MAX_IMAGE_REQUEST_BYTES = 7_000_000
