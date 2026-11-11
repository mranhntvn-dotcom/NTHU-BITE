#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
PYTHON_BIN="${BITE_PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  for candidate in "$ROOT_DIR/backend/.venv/bin/python" "$ROOT_DIR/.venv/bin/python"; do
    if [[ -x "$candidate" ]]; then PYTHON_BIN="$candidate"; break; fi
  done
fi
PYTHON_BIN="${PYTHON_BIN:-python3}"
# All API tests use disposable fixtures; never require or migrate a personal DB.
(cd backend && "$PYTHON_BIN" -m pytest)
"$PYTHON_BIN" -m pytest scripts/test*.py
"$PYTHON_BIN" -m ruff check backend
(cd apps/client && npm test && npm run typecheck && npm run lint)
echo "All requested automated checks passed. Native/device acceptance is separate."
