#!/usr/bin/env bash
# Clean pitch database, separate from the developer DB (backend/data/bite.db is never opened here).
#   scripts/pitch.sh reset   delete and recreate backend/data/pitch.db (schema only)
#   scripts/pitch.sh nutrition  copy dish_nutritions from bite.db (read-only) into pitch.db
#   scripts/pitch.sh start   backend + web client on pitch.db (Ctrl+C stops both)
#   scripts/pitch.sh seed    with `start` running: photos, demo seed, 70 s wait, then live bots
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PY="${BITE_PYTHON:-}"
for c in "$ROOT/backend/.venv/bin/python" "$ROOT/.venv/bin/python"; do
  [[ -z "$PY" && -x "$c" ]] && PY="$c"
done
PY="${PY:-python3}"

DB="$ROOT/backend/data/pitch.db"
MEDIA="$ROOT/backend/data/private_media/pitch"
export DATABASE_URL="sqlite:///$DB"
export MEDIA_DIRECTORY="$MEDIA"
export DEMO_BOTS_STATE="$ROOT/.local/pitch-bots-state.json"

copy_nutrition() {  # bite.db opened read-only; only dish ids present in pitch.db
  "$PY" - "$ROOT/backend/data/bite.db" "$DB" <<'PYEOF'
import sqlite3, sys
src_path, dst_path = sys.argv[1:]
try:
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    rows = src.execute("select dish_id, kcal, protein_g, carb_g, fat_g, is_demo from dish_nutritions").fetchall()
except sqlite3.Error as error:
    print(f"WARNING: no nutrition copied, cannot read bite.db ({error})"); sys.exit(0)
dst = sqlite3.connect(dst_path)
ids = {r[0] for r in dst.execute("select id from dishes")}
dst.executemany("insert or replace into dish_nutritions values (?,?,?,?,?,?)", [r for r in rows if r[0] in ids])
dst.commit()
print(f"Nutrition rows in pitch.db: {dst.execute('select count(*) from dish_nutritions').fetchone()[0]}")
PYEOF
}

case "${1:-}" in
  nutrition)
    [[ -f "$DB" ]] || { echo "No pitch.db yet. Run: scripts/pitch.sh reset"; exit 1; }
    copy_nutrition
    ;;
  reset)
    # Refuse anything but the pitch paths, so a typo can never touch bite.db.
    [[ "$DB" == "$ROOT/backend/data/pitch.db" && "$MEDIA" == "$ROOT/backend/data/private_media/pitch" ]] || exit 1
    rm -f "$DB" "$DB-wal" "$DB-shm" "$DEMO_BOTS_STATE"
    rm -rf "$MEDIA"; mkdir -p "$MEDIA" "$ROOT/.local"
    (cd backend && "$PY" -m alembic upgrade head)
    for catalog in campus fengyun shuimu; do  # real menus, into pitch.db only
      (cd backend && "$PY" -m app.modules.food.import_catalog "data/${catalog}_food_catalog.json" --database "$DB")
    done
    copy_nutrition
    echo "Pitch database recreated: $DB"
    ;;
  start)
    [[ -f "$DB" ]] || { echo "No pitch.db yet. Run: scripts/pitch.sh reset"; exit 1; }
    trap 'kill $(jobs -p) 2>/dev/null || true' INT TERM EXIT
    (cd backend && "$PY" -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
    (cd apps/client && EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1 npx expo start --web --localhost --port 8081) &
    echo "Pitch app: http://localhost:8081 (API http://127.0.0.1:8000). Ctrl+C stops both."
    wait
    ;;
  seed)
    curl -sf http://127.0.0.1:8000/api/v1/health >/dev/null || { echo "Start the backend first: scripts/pitch.sh start"; exit 1; }
    compgen -G "$ROOT/backend/data/demo-photos/*.jpg" >/dev/null || "$PY" scripts/demo_photos.py
    "$PY" scripts/seed_demo.py
    echo "Waiting 70 s for the auth rate limit..."
    sleep 70
    exec "$PY" scripts/demo_bots.py
    ;;
  *)
    echo "Usage: scripts/pitch.sh reset|start|seed|nutrition"; exit 2
    ;;
esac
