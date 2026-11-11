"""Durable checkpoint runner. Uses only Python's standard library.

Run start BEFORE editing and finish AFTER editing. A killed runner leaves an
in_progress journal on disk. finish never calls an unrun check successful.
"""
import argparse
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def timestamp():
    return datetime.now(UTC).isoformat()


def atomic_write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def read_manifest(root=ROOT):
    return json.loads((root / "docs/checkpoints.json").read_text(encoding="utf-8"))


def save_manifest(manifest, root=ROOT):
    atomic_write(root / "docs/checkpoints.json", json.dumps(manifest, indent=2) + "\n")
    render_progress(manifest, root)


def render_progress(manifest, root=ROOT):
    lines = [
        "# NTHU BITE progress", "",
        "Generated from docs/checkpoints.json. Read docs/RESUME.md before resuming.",
        "Root planning documents remain authoritative; dated user approvals may update them.", "",
        f"Task: {manifest['task']}. {manifest['authority']}", "",
        "## Checkpoint status", "",
        "| ID | Task | Status | Evidence / next action |",
        "| --- | --- | --- | --- |",
    ]
    for cp in manifest["checkpoints"]:
        note = cp.get("note", "").replace("|", "/").replace("\n", " ")
        lines.append(f"| {cp['id']} | {cp['title']} | {cp['status']} | {note} |")
    lines += ["", "## Completed tasks", ""]
    verified = [cp for cp in manifest["checkpoints"] if cp["status"] == "verified"]
    lines += [f"- {cp['id']}: {cp['scope']}" for cp in verified] or ["- None verified yet."]
    lines += ["", "## Source written but runtime unverified", ""]
    for cp in manifest["checkpoints"]:
        if cp.get("implementation") and cp["status"] != "verified":
            lines.append(f"- {cp['id']}: {cp['implementation']}")
    lines += ["", "## Remaining tasks and exact next steps", ""]
    for cp in manifest["checkpoints"]:
        if cp["status"] != "verified":
            lines += [
                f"- {cp['id']}: {cp['scope']}",
                f"  Files: {cp['files']}.",
                f"  Start: python scripts/checkpoint.py start {cp['id']}",
                f"  Verify and save: python scripts/checkpoint.py finish {cp['id']}",
                f"  Next: {cp['next']}",
            ]
    lines += ["", "## Current blockers", ""]
    lines += [f"- {x}" for x in manifest["blockers"]] or ["- None recorded."]
    lines += ["", "## Decision state", ""]
    lines += [f"- {x}" for x in manifest["decisions"]]
    lines += ["", "## Always follow", ""]
    lines += [f"- {x}" for x in manifest["constraints"]]
    lines += [
        "- A verified checkpoint means its listed automated checks passed; it does not imply",
        "  human UI testing, approval, installation, or startup not covered by those checks.",
        "- See docs/checkpoints/<ID>.json for actual command results and interruption state.",
        "- Review docs/handoffs/<ID>.md and docs/PR_DESCRIPTION.md before integration.", "",
    ]
    atomic_write(root / "docs/PROGRESS.md", "\n".join(lines))


def handoff(cp, journal, root=ROOT):
    lines = [
        f"# {cp['id']} Handoff - {cp['title']}", "",
        "**Owner:** Project lead (user)",
        "**AI agent:** Codex",
        "**Branch / PR / Issue:** Direct user assignment; feature/mvp-completion; no push or merge",
        f"**Date:** {timestamp()}",
        f"**Status:** {cp['status']} (not merged; human review pending)", "",
        "## Summary", "", cp["scope"], "", cp.get("note", ""),
        "", "## Source state", "", cp.get("implementation", "See checkpoint scope."),
        "", "## Changed files", "", cp["files"],
        "", "## API / schema / shared-contract impact", "",
        "See docs/API.md, docs/SCHEMA.md and docs/features/LOCAL-MVP.md where present.",
        "Root planning documents are preserved. See saved MVP-COMPLETION approvals.",
        "", "## Actual tests and results", "",
    ]
    for result in journal.get("results", []):
        command = " ".join(result["argv"])
        lines += [
            f"- cwd={result['cwd']}; {command}: {result['status']}.",
            "  See the JSON journal for exit code and captured output.",
        ]
    if not journal.get("results"):
        lines.append("- No checks run in this checkpoint attempt.")
    lines += [
        "- Manual browser/device UI: not run unless explicitly recorded in MANUAL_TESTS.md.",
        "", "## Known problems / incomplete criteria", "",
        "Missing dependencies or failing checks keep this checkpoint unverified.",
        "See docs/PROGRESS.md for current blockers and pending owner decisions.",
        "", "## Integration notes and next agent instructions", "", cp["next"],
        f"Verify again: python scripts/checkpoint.py finish {cp['id']}",
        "", "## Security/privacy notes", "", cp["security"], "",
    ]
    atomic_write(root / "docs/handoffs" / f"{cp['id']}.md", "\n".join(lines))


def resolved_argv(argv, cwd):
    resolved = list(argv)
    if ("/" in resolved[0] or "\\" in resolved[0]) and not Path(resolved[0]).is_absolute():
        resolved[0] = str((cwd / resolved[0]).resolve())
    return resolved


def run_checkpoint(action, identifier, root=ROOT):
    manifest = read_manifest(root)
    cp = next((x for x in manifest["checkpoints"] if x["id"] == identifier), None)
    if cp is None:
        raise ValueError(f"Unknown checkpoint: {identifier}")
    journal_path = root / "docs/checkpoints" / f"{identifier}.json"
    previous = (
        json.loads(journal_path.read_text(encoding="utf-8")) if journal_path.exists() else None
    )
    history = previous.get("history", []) if previous else []
    if previous:
        history.append({k: v for k, v in previous.items() if k != "history"})
    journal = {
        "id": identifier, "action": action, "started_at": timestamp(),
        "status": "in_progress", "results": [], "history": history[-10:],
    }
    cp["status"] = "in_progress"
    cp["note"] = "Source may be partial; current attempt has not passed all listed checks."
    atomic_write(journal_path, json.dumps(journal, indent=2) + "\n")
    save_manifest(manifest, root)
    handoff(cp, journal, root)
    if action == "start":
        print(f"{identifier}: in_progress saved. Implement the documented scope.")
        return 0
    try:
        for check in cp["checks"]:
            result = {**check, "status": "running", "started_at": timestamp()}
            journal["results"].append(result)
            atomic_write(journal_path, json.dumps(journal, indent=2) + "\n")
            try:
                completed = subprocess.run(
                    resolved_argv(check["argv"], root / check["cwd"]),
                    cwd=root / check["cwd"], capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=240,
                    shell=False,
                )
                result.update(
                    exit_code=completed.returncode,
                    output=(completed.stdout + completed.stderr)[-16000:],
                    status="passed" if completed.returncode == 0 else "failed",
                )
            except (OSError, subprocess.TimeoutExpired) as error:
                result.update(status="not_completed", output=str(error), exit_code=None)
            result["finished_at"] = timestamp()
            atomic_write(journal_path, json.dumps(journal, indent=2) + "\n")
            print(f"{identifier}: {' '.join(check['argv'])}: {result['status']}")
    finally:
        passed = bool(journal["results"]) and all(
            x["status"] == "passed" for x in journal["results"]
        )
        cp["status"] = "verified" if passed else "unverified"
        cp["note"] = (
            "Listed automated checks passed; manual UI/review remains separate."
            if passed else "Checks failed or could not run. Read checkpoint journal before retry."
        )
        journal.update(status=cp["status"], finished_at=timestamp())
        atomic_write(journal_path, json.dumps(journal, indent=2) + "\n")
        save_manifest(manifest, root)
        handoff(cp, journal, root)
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "finish", "status"])
    parser.add_argument("identifier", nargs="?")
    args = parser.parse_args()
    if args.action == "status":
        render_progress(read_manifest())
        print((ROOT / "docs/PROGRESS.md").read_text(encoding="utf-8"))
        return 0
    if not args.identifier:
        parser.error("identifier is required for start/finish")
    return run_checkpoint(args.action, args.identifier)


if __name__ == "__main__":
    raise SystemExit(main())
