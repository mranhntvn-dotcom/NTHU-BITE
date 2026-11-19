"""Run the verification available without third-party installation.

Passing this script verifies only the named local checks. It does not run
FastAPI/SQLAlchemy/Argon2 or Expo, nor replace strict TS/lint/manual UI gates.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    node = shutil.which("node")
    if node is None:
        print("BLOCKED: Node is needed for the dependency-free client tests.")
        return 2
    checks = [
        (ROOT, [sys.executable, "-m", "unittest", "discover", "-s", "scripts",
                "-p", "test_checkpoint.py", "-v"]),
    ]
    for name in ("test_test_account.py", "test_run_local.py"):
        checks.append((ROOT, [sys.executable, "-m", "unittest", "discover",
                              "-s", "scripts", "-p", name, "-v"]))
    for name in ("test_schema.py", "test_rate_limit.py", "test_planner.py", "test_import_catalog.py"):
        checks.append((ROOT / "backend", [
            sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", name, "-v",
        ]))
    checks += [
        (ROOT, [node, "--test", "apps/client/tests/api.test.mjs",
                "apps/client/tests/session.test.mjs", "apps/client/tests/validation.test.mjs",
                "apps/client/tests/auth-form.test.mjs"]),
        (ROOT, [sys.executable, "-m", "compileall", "-q",
                "backend/app", "backend/migrations", "backend/tests", "scripts"]),
    ]
    failed = False
    for cwd, argv in checks:
        result = subprocess.run(argv, cwd=cwd, timeout=60, check=False)
        print("CHECK:", " ".join(argv), "exit=", result.returncode, flush=True)
        failed |= result.returncode != 0
    for path in sorted((ROOT / "apps/client/src").rglob("*.ts")):
        result = subprocess.run([node, "--check", str(path)], timeout=10, check=False)
        print("TS syntax only:", path.relative_to(ROOT), "exit=", result.returncode)
        failed |= result.returncode != 0
    for name in ("package.json", "app.json", "tsconfig.json"):
        try:
            json.loads((ROOT / "apps/client" / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print("FAILED JSON:", name)
            failed = True
    if not failed:
        print("PASS: named offline checks only; full API/Expo/type/lint/startup still pending.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
