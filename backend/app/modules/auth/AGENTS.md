# Accounts/Profile — Member B

Own account/profile/avatar implementation under root ownership rules. Auth is a
dependency of every feature: session/token/password/identity or privacy changes
require impact approval even inside this directory. Preserve stable IDs and
legacy username mapping; do not rename DB columns or add auth providers as cleanup.
Expose account lookups through interface.py, preserve callers and regression tests.
