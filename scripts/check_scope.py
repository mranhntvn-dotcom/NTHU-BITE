"""Read-only feature scope gate; human review remains required for approvals."""
import argparse
import fnmatch
import json
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def normalized_path(value):
    value = value.replace("\\", "/")
    parts = value.split("/")
    if not value or value.startswith("/") or ":" in value or any(
        part in ("", ".", "..") for part in parts
    ):
        raise ValueError("Paths must be exact repository-relative paths without dot segments")
    return PurePosixPath(value).as_posix()


def load_policy(path):
    policy = json.loads(Path(path).read_text(encoding="utf-8"))
    if policy.get("version") != 1 or policy.get("default_owner") != "shared":
        raise ValueError("Unsupported ownership policy; default must be shared")
    owners = policy.get("owners")
    if not isinstance(owners, list) or set(owners) != {"food", "social", "together"}:
        raise ValueError("Policy must define food, social and together owners")
    rules = policy.get("rules")
    if not isinstance(rules, list):
        raise ValueError("Ownership rules must be a list")
    for rule in rules:
        if not isinstance(rule, dict) or rule.get("owner") not in {*owners, "shared"}:
            raise ValueError("Invalid rule owner")
        if not isinstance(rule.get("pattern"), str) or not rule["pattern"]:
            raise ValueError("Rule pattern must be nonempty")
    return policy


def owner_for(path, policy):
    path = normalized_path(path)
    for rule in policy["rules"]:
        if fnmatch.fnmatchcase(path, rule["pattern"]):
            return rule["owner"]
    return policy["default_owner"]


def violations(paths, owner, policy, approved_shared=()):
    if owner not in policy["owners"]:
        raise ValueError("Unknown feature owner")
    approved = {normalized_path(path) for path in approved_shared}
    rejected = []
    for path in sorted({normalized_path(path) for path in paths}):
        actual = owner_for(path, policy)
        if actual == owner or (actual == "shared" and path in approved):
            continue
        rejected.append((path, actual))
    return rejected


def git(root, *args):
    result = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, check=False,
    )
    if result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or f"Git exited with {result.returncode}")
    return result.stdout


def changed_paths(root, base):
    """Include branch commits, index, worktree and untracked; both sides of renames."""
    merge_base = git(root, "merge-base", "--", base, "HEAD").decode("ascii").strip()
    if not merge_base:
        raise RuntimeError("No merge base; review the selected base reference")
    paths = set()
    commands = [
        ("diff", "--no-renames", "--name-only", "-z", merge_base, "HEAD", "--"),
        ("diff", "--no-renames", "--name-only", "-z", "--cached", "HEAD", "--"),
        ("diff", "--no-renames", "--name-only", "-z", "--"),
        ("ls-files", "--others", "--exclude-standard", "-z", "--"),
    ]
    for args in commands:
        paths.update(
            value.decode("utf-8", errors="surrogateescape")
            for value in git(root, *args).split(b"\0") if value
        )
    return paths


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, choices=["food", "social", "together"])
    parser.add_argument("--base", required=True, help="Reviewed PR base, usually origin/main")
    parser.add_argument(
        "--approved-shared", action="append", default=[], metavar="PATH",
        help="Exact shared path with separately recorded human approval; repeatable",
    )
    args = parser.parse_args(argv)
    try:
        policy = load_policy(ROOT / "docs/ownership.json")
        paths = changed_paths(ROOT, args.base)
        rejected = violations(paths, args.owner, policy, args.approved_shared)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Scope: {args.owner}; base: {args.base}; changed paths: {len(paths)}")
    for path, actual in rejected:
        print(f"BLOCKED [{actual}] {path}")
    if rejected:
        print("FAIL: out-of-scope paths require coordination; no files were changed.")
        return 1
    print("PASS: file ownership only; task boundaries, approvals and tests still need review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
