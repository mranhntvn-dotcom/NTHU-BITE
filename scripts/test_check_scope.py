"""Behavioral tests for ownership boundaries and real Git change collection."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_scope


class ScopePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = check_scope.load_policy(check_scope.ROOT / "docs/ownership.json")

    def test_current_feature_paths_and_tab_parentheses(self):
        examples = {
            "apps/client/app/(tabs)/index.tsx": "food",
            "apps/client/app/(tabs)/planner.tsx": "food",
            "backend/app/modules/auth/router.py": "social",
            "apps/client/app/(tabs)/profile.tsx": "social",
            "backend/app/modules/together/policy.py": "together",
            "docs/handoffs/FOOD-014.md": "food",
        }
        for path, expected in examples.items():
            with self.subTest(path=path):
                self.assertEqual(check_scope.owner_for(path, self.policy), expected)

    def test_shared_and_unknown_paths_fail_closed(self):
        paths = [
            "apps/client/src/api/client.ts", "backend/migrations/versions/new.py",
            "backend/app/core/security.py", "apps/client/app/(tabs)/_layout.tsx",
            "new/unclassified.py", "docs/ownership.json",
        ]
        self.assertEqual(len(check_scope.violations(paths, "food", self.policy)), len(paths))
        self.assertTrue(all(check_scope.owner_for(p, self.policy) == "shared" for p in paths))

    def test_nested_agent_rules_cannot_be_claimed_by_feature(self):
        self.assertEqual(
            check_scope.owner_for("backend/app/modules/food/AGENTS.md", self.policy), "shared",
        )

    def test_exact_shared_approval_does_not_approve_other_shared_or_foreign_files(self):
        paths = ["docs/API.md", "docs/SCHEMA.md", "backend/app/modules/social/router.py"]
        result = check_scope.violations(paths, "food", self.policy, paths[:1] + paths[2:])
        self.assertEqual(result, [
            ("backend/app/modules/social/router.py", "social"), ("docs/SCHEMA.md", "shared"),
        ])

    def test_windows_separators_and_exact_approval_paths(self):
        self.assertEqual(check_scope.violations(
            [r"docs\API.md"], "food", self.policy, ["docs/API.md"],
        ), [])

    def test_path_traversal_and_absolute_approvals_are_rejected(self):
        for path in ("../docs/API.md", "/docs/API.md", "C:/repo/docs/API.md", "docs/./API.md"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                check_scope.violations(["docs/API.md"], "food", self.policy, [path])

    def test_invalid_policy_does_not_silently_allow_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            path.write_text(json.dumps({"version": 1, "default_owner": "food"}))
            with self.assertRaises(ValueError):
                check_scope.load_policy(path)


class GitCollectionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.run_git("init", "-q")
        self.run_git("config", "user.name", "Scope Test")
        self.run_git("config", "user.email", "scope@example.invalid")
        for path in ("old.ts", "staged.ts", "unstaged.ts", "index-only.ts", "delete.ts"):
            (self.root / path).write_text("baseline\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("ignored/\n", encoding="utf-8")
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "baseline")
        self.base = self.run_git("rev-parse", "HEAD").strip()

    def run_git(self, *args):
        result = subprocess.run(
            ["git", *args], cwd=self.root, capture_output=True, text=True, check=True,
        )
        return result.stdout

    def test_branch_index_worktree_untracked_and_rename_are_all_checked(self):
        (self.root / "committed.ts").write_text("commit\n", encoding="utf-8")
        self.run_git("add", "committed.ts")
        self.run_git("commit", "-qm", "feature")
        self.run_git("mv", "old.ts", "renamed space.ts")
        (self.root / "staged.ts").write_text("staged\n", encoding="utf-8")
        (self.root / "index-only.ts").write_text("staged\n", encoding="utf-8")
        self.run_git("add", "staged.ts", "index-only.ts")
        # Net worktree equals HEAD, but the staged change would still be committed.
        (self.root / "index-only.ts").write_text("baseline\n", encoding="utf-8")
        (self.root / "unstaged.ts").write_text("unstaged\n", encoding="utf-8")
        (self.root / "delete.ts").unlink()
        (self.root / "untracked space.ts").write_text("new\n", encoding="utf-8")
        (self.root / "ignored").mkdir()
        (self.root / "ignored/cache.txt").write_text("cache\n", encoding="utf-8")
        before = self.run_git("status", "--porcelain=v1")
        self.assertEqual(check_scope.changed_paths(self.root, self.base), {
            "committed.ts", "old.ts", "renamed space.ts", "staged.ts", "index-only.ts",
            "unstaged.ts", "delete.ts", "untracked space.ts",
        })
        self.assertEqual(self.run_git("status", "--porcelain=v1"), before)

    def test_missing_base_is_error_not_pass(self):
        with self.assertRaises(RuntimeError):
            check_scope.changed_paths(self.root, "missing-reference")

    def test_clean_baseline_has_no_changes(self):
        self.assertEqual(check_scope.changed_paths(self.root, self.base), set())


if __name__ == "__main__":
    unittest.main()
