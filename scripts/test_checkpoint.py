import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import checkpoint


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.cp = {
            "id": "TEST", "title": "Test", "scope": "Independent check.",
            "files": "test.py", "next": "Resume", "security": "Synthetic only",
            "status": "pending",
            "checks": [{"cwd": ".", "argv": [sys.executable, "-c", "print('ok')"]}],
        }
        self.manifest = {
            "task": "TEST", "authority": "Test", "constraints": [],
            "decisions": [], "blockers": [], "checkpoints": [self.cp],
        }
        checkpoint.save_manifest(self.manifest, self.root)

    def saved(self):
        return checkpoint.read_manifest(self.root)["checkpoints"][0]

    def test_start_is_persisted_before_work(self):
        self.assertEqual(checkpoint.run_checkpoint("start", "TEST", self.root), 0)
        self.assertEqual(self.saved()["status"], "in_progress")
        self.assertTrue((self.root / "docs/handoffs/TEST.md").exists())

    def test_passing_checks_save_actual_evidence(self):
        self.assertEqual(checkpoint.run_checkpoint("finish", "TEST", self.root), 0)
        self.assertEqual(self.saved()["status"], "verified")
        journal = json.loads((self.root / "docs/checkpoints/TEST.json").read_text())
        self.assertEqual(journal["results"][0]["output"], "ok\n")

    def test_failed_check_is_never_verified(self):
        self.cp["checks"][0]["argv"] = [sys.executable, "-c", "raise SystemExit(2)"]
        checkpoint.save_manifest(self.manifest, self.root)
        self.assertEqual(checkpoint.run_checkpoint("finish", "TEST", self.root), 1)
        self.assertEqual(self.saved()["status"], "unverified")

    def test_missing_executable_records_blocker(self):
        self.cp["checks"][0]["argv"] = ["definitely-nonexistent-bite-command.exe"]
        checkpoint.save_manifest(self.manifest, self.root)
        self.assertEqual(checkpoint.run_checkpoint("finish", "TEST", self.root), 1)
        self.assertEqual(self.saved()["status"], "unverified")

    def test_relative_executable_resolves_inside_checkpoint_cwd(self):
        resolved = checkpoint.resolved_argv(
            [".venv/Scripts/python.exe", "-m", "pytest"], self.root / "backend"
        )
        self.assertEqual(
            resolved[0], str((self.root / "backend/.venv/Scripts/python.exe").resolve())
        )
        self.assertEqual(resolved[1:], ["-m", "pytest"])

    def test_interrupted_check_is_saved_as_unverified(self):
        with patch("checkpoint.subprocess.run", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                checkpoint.run_checkpoint("finish", "TEST", self.root)
        self.assertEqual(self.saved()["status"], "unverified")
        journal = json.loads((self.root / "docs/checkpoints/TEST.json").read_text())
        self.assertEqual(journal["results"][0]["status"], "running")
        self.assertTrue((self.root / "docs/handoffs/TEST.md").exists())

    def test_unknown_checkpoint_does_not_modify_files(self):
        before = (self.root / "docs/checkpoints.json").read_bytes()
        with self.assertRaises(ValueError):
            checkpoint.run_checkpoint("start", "UNKNOWN", self.root)
        self.assertEqual((self.root / "docs/checkpoints.json").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
