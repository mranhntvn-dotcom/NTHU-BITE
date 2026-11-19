"""Measure first-party source across the whole repository, including tests/tools.

This is a transparent engineering metric, not a claim about the TA's grading
formula. Generated exports, dependencies, agent skills and binary assets do not
constitute maintained application source. Documentation prose is not code.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

LANGUAGES = {
    '.py': 'Python', '.ts': 'TypeScript', '.tsx': 'TypeScript',
    '.js': 'JavaScript', '.jsx': 'JavaScript', '.mjs': 'JavaScript', '.cjs': 'JavaScript',
    '.html': 'HTML', '.css': 'CSS', '.scss': 'CSS', '.sass': 'CSS',
    '.sql': 'SQL', '.sh': 'Shell', '.bash': 'Shell', '.ps1': 'PowerShell',
    '.swift': 'Swift', '.kt': 'Kotlin', '.java': 'Java', '.c': 'C', '.h': 'C',
    '.cpp': 'C++', '.rs': 'Rust', '.go': 'Go', '.vue': 'Vue', '.svelte': 'Svelte',
}
EXCLUDED = frozenset({
    'node_modules', '__pycache__', '.git', '.venv', 'venv', '.env', '.cache',
    '.local', '.expo', '.pytest_cache', '.mypy_cache', '.ruff_cache',
    '.agents', '.codex', '.claude', '.antigravity', 'artifacts', 'dist',
    'build', 'coverage', 'htmlcov', 'playwright-report', 'test-results',
})


def measure(root: Path) -> dict:
    languages: dict[str, dict[str, int]] = {}
    files = []
    # Prune excluded directories before walking: never read environments/media.
    def walk(directory: Path):
        for path in sorted(directory.iterdir()):
            if path.is_symlink() or path.name in EXCLUDED:
                continue
            if path.is_dir():
                yield from walk(path)
            elif path.suffix.lower() in LANGUAGES and not path.name.endswith('.d.ts'):
                yield path
    for path in walk(root):
        raw = path.read_bytes()
        language = LANGUAGES[path.suffix.lower()]
        nonblank = sum(bool(line.strip()) for line in raw.decode('utf-8').splitlines())
        entry = languages.setdefault(language, {'files': 0, 'nonblank_lines': 0, 'bytes': 0})
        entry['files'] += 1
        entry['nonblank_lines'] += nonblank
        entry['bytes'] += len(raw)
        files.append({'path': path.relative_to(root).as_posix(), 'language': language,
                      'nonblank_lines': nonblank, 'bytes': len(raw)})
    lines = sum(v['nonblank_lines'] for v in languages.values())
    size = sum(v['bytes'] for v in languages.values())
    python = languages.get('Python', {'nonblank_lines': 0, 'bytes': 0})
    return {'languages': languages, 'total_nonblank_lines': lines, 'total_bytes': size,
            'python_line_percent': round(100 * python['nonblank_lines'] / lines, 2) if lines else 0,
            'python_byte_percent': round(100 * python['bytes'] / size, 2) if size else 0,
            'excluded_directory_names': sorted(EXCLUDED), 'files': files,
            'grading_definition': 'Unverified with TA; counts all maintained first-party source, tests and tooling.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path)
    parser.add_argument('--minimum-python', type=float, default=50, help='Python line share must be strictly greater than this threshold')
    args = parser.parse_args()
    report = measure(args.root.resolve())
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}, indent=2))
    return 0 if report['python_line_percent'] > args.minimum_python else 1


if __name__ == '__main__':
    raise SystemExit(main())
