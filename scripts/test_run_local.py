"""Exercise the Windows launcher's safe preflight without installing or starting anything."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("powershell.exe")
SCHEMA_HEAD = max(
    path.name[1:5] for path in (ROOT / "backend/migrations/versions").glob("v[0-9][0-9][0-9][0-9]_*.py")
)


class SchemaVersionTests(unittest.TestCase):
    """A new migration must not leave a local tool waiting for an older schema."""

    def test_launcher_has_no_fixed_schema_version(self):
        launcher = (ROOT / "scripts/run-local.ps1").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"\b00\d\d\b", launcher), [])

    def test_backend_and_helpers_use_the_newest_migration(self):
        for path, pattern in {
            "backend/app/main.py": r'SCHEMA_VERSION = "(\d{4})"',
            "scripts/create_test_account.py": r'"schema_version"\) != "(\d{4})"',
            "scripts/migrate_local.py": r'revision == \("(\d{4})",\)',
        }.items():
            with self.subTest(path=path):
                found = re.findall(pattern, (ROOT / path).read_text(encoding="utf-8"))
                self.assertEqual(found, [SCHEMA_HEAD])


@unittest.skipUnless(POWERSHELL, "Windows PowerShell is required")
class LauncherPreflightTests(unittest.TestCase):
    def run_launcher(self, *args):
        return subprocess.run(
            [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(ROOT / "scripts/run-local.ps1"), *args],
            cwd=ROOT, capture_output=True, text=True, timeout=15,
        )

    def mutable_snapshot(self):
        paths = [ROOT / "backend/.env", ROOT / "apps/client/.env",
                 ROOT / ".local/test-account-username.json"]
        return {str(path): path.read_bytes() if path.exists() else None for path in paths}

    def missing_backend(self):
        python = ROOT / "backend/.venv/Scripts/python.exe"
        if not python.exists():
            return True
        result = subprocess.run([str(python), "-c",
            "import importlib.util,json; print(json.dumps([n for n in "
            "['fastapi','uvicorn','sqlalchemy','alembic','argon2',"
            "'pydantic_settings','email_validator','PIL','qrcode',"
            "'httpx','numpy','onnxruntime','tzdata'] "
            "if importlib.util.find_spec(n) is None]))"],
            capture_output=True, text=True, timeout=5, check=True)
        return bool(json.loads(result.stdout))

    def test_check_only_reports_dependencies_without_writing_local_configuration(self):
        before = self.mutable_snapshot()
        result = self.run_launcher("-CheckOnly")
        client_installed = (ROOT / "apps/client/node_modules/.bin/expo.cmd").exists()
        expected = 2 if self.missing_backend() or not client_installed else 0
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertIn("Backend packages", result.stdout)
        self.assertEqual(self.mutable_snapshot(), before)

    def test_setup_check_only_does_not_install_or_create_account(self):
        before = self.mutable_snapshot()
        result = self.run_launcher("-Setup", "-CheckOnly")
        self.assertIn(result.returncode, (0, 2), result.stdout + result.stderr)
        self.assertNotIn("Installing", result.stdout)
        self.assertEqual(self.mutable_snapshot(), before)

    def test_missing_dependencies_fail_before_startup_or_configuration_write(self):
        if not self.missing_backend():
            self.skipTest(
                "Backend dependencies installed; live startup belongs to integration tests."
            )
        before = self.mutable_snapshot()
        result = self.run_launcher()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Cannot start FastAPI", result.stdout + result.stderr)
        self.assertNotIn("Installing", result.stdout)
        self.assertEqual(self.mutable_snapshot(), before)


if __name__ == "__main__":
    unittest.main()
