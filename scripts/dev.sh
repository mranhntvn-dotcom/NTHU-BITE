#!/usr/bin/env bash
set -euo pipefail

# Find repository root
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# Resolve Python interpreter
PYTHON_BIN="${BITE_PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  for candidate in "$ROOT_DIR/backend/.venv/bin/python" "$ROOT_DIR/.venv/bin/python"; do
    if [[ -x "$candidate" ]]; then PYTHON_BIN="$candidate"; break; fi
  done
fi
PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! "$PYTHON_BIN" -c 'import fastapi, sqlalchemy, uvicorn' 2>/dev/null; then
  echo "Backend dependencies unavailable. Use Python from .python-version and install backend/requirements.txt."
  echo "Set BITE_PYTHON to your installed environment interpreter."
  exit 1
fi
if ! node -e 'const [major,minor]=process.versions.node.split(".").map(Number); process.exit(major === 24 && minor >= 20 ? 0 : 1)' 2>/dev/null; then
  echo "Use the Node version pinned in .nvmrc (24.20 or later within24.x)."
  exit 1
fi

echo "=================================================="
echo " Starting NTHU BITE Local Development Environment"
echo "=================================================="
echo "Python: $PYTHON_BIN"
echo "Node:   $(node --version 2>/dev/null || echo 'not found')"
echo "Root:   $ROOT_DIR"
echo "--------------------------------------------------"

# Verify SQLite database
DATABASE_PATH="$(cd backend && "$PYTHON_BIN" -c 'from pathlib import Path; from sqlalchemy.engine import make_url; from app.core.config import settings; print(Path(make_url(settings.database_url).database).resolve())')"
"$PYTHON_BIN" scripts/database_check.py --database "$DATABASE_PATH"

# Check if ports 8000 or 8081 are already in use
check_port() {
  local port="$1"
  if command -v ss >/dev/null 2>&1; then
    if ss -tulpn | grep -q ":${port} "; then
      echo "ERROR: Port $port is already in use. Please stop the running process first."
      exit 1
    fi
  elif command -v lsof >/dev/null 2>&1; then
    if lsof -i ":${port}" >/dev/null 2>&1; then
      echo "ERROR: Port $port is already in use. Please stop the running process first."
      exit 1
    fi
  fi
}

check_port 8000
check_port 8081

# Cleanup handler on exit
BACKEND_PID=""
EXPO_PID=""

cleanup() {
  echo ""
  echo "Shutting down NTHU BITE servers..."
  if [[ -n "$BACKEND_PID" ]] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    echo "Stopping FastAPI backend (PID $BACKEND_PID)..."
    kill -TERM "$BACKEND_PID" 2>/dev/null || true
  fi
  if [[ -n "$EXPO_PID" ]] && kill -0 "$EXPO_PID" 2>/dev/null; then
    echo "Stopping Expo client (PID $EXPO_PID)..."
    kill -TERM "$EXPO_PID" 2>/dev/null || true
  fi
  wait 2>/dev/null || true
  echo "All servers stopped cleanly."
}

trap cleanup INT TERM EXIT

# Start FastAPI backend
echo "Starting FastAPI backend on http://127.0.0.1:8000 ..."
(cd backend && "$PYTHON_BIN" -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
BACKEND_PID=$!

# Wait briefly for backend health
for i in {1..30}; do
  if curl -sf http://127.0.0.1:8000/api/v1/health >/dev/null 2>&1; then
    echo "✓ FastAPI backend ready at http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)"
    break
  fi
  sleep 0.5
done

if ! curl -sf http://127.0.0.1:8000/api/v1/health >/dev/null; then
  echo "Backend did not become ready. Inspect its startup error before launching the client."
  exit 1
fi
# Start Expo client web
echo "Starting Expo client web on http://localhost:8081 ..."
(cd apps/client && EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1 npx expo start --web --localhost --port 8081) &
EXPO_PID=$!

echo "--------------------------------------------------"
echo "🚀 Application is running:"
echo "   - Web App:      http://localhost:8081"
echo "   - Backend API:  http://127.0.0.1:8000"
echo "   - API Docs:     http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers."
echo "--------------------------------------------------"

# Wait for both processes
wait
