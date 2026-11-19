"""Export actual FastAPI OpenAPI after installing backend dependencies."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    if importlib.util.find_spec("fastapi") is None:
        print("BLOCKED: install backend requirements before exporting OpenAPI.")
        return 2
    sys.path.insert(0, str(ROOT / "backend"))
    from app.main import app

    output = ROOT / "docs/openapi.json"
    temporary = output.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    print("Exported docs/openapi.json. Review against apps/client/src/api/types.ts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
