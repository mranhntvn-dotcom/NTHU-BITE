"""Rotate only the dedicated local demo account whose current password matches.

No network, role changes, user deletion, or Git history editing. Values stay local.
"""
import argparse
import json
import os
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

ROOT = Path(__file__).resolve().parents[1]


def rotate(database: Path, credentials: Path):
    if credentials.is_symlink() or not credentials.is_file() or not database.is_file():
        raise ValueError("Existing regular credential file and database required")
    data = json.loads(credentials.read_text(encoding="utf-8"))
    identifier = data.get("username", data.get("email"))
    if identifier not in {"test.account", "test.account@example.com"}:
        raise ValueError("Refusing to change any account except the dedicated demo account")
    pending = credentials.with_suffix(".pending.json")
    if pending.exists():
        raise ValueError("Pending rotation exists; reconcile it before retrying")
    hasher = PasswordHasher()
    with closing(sqlite3.connect(database, timeout=10)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT id,password_hash FROM users WHERE email=?",
                         (identifier,)).fetchone()
        if row is None:
            raise ValueError("Demo account absent; credentials preserved")
        try:
            hasher.verify(row[1], data["password"])
        except VerificationError:
            raise ValueError("Existing password does not match; account preserved") from None
        data["password"] = secrets.token_urlsafe(32)
        descriptor = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        db.execute("UPDATE users SET password_hash=? WHERE id=?",
                   (hasher.hash(data["password"]), row[0]))
        db.execute("DELETE FROM auth_sessions WHERE user_id=?", (row[0],))
    # If filesystem replacement fails after commit, pending retains the new
    # password for local reconciliation. Never report values or overwrite it.
    os.replace(pending, credentials)
    return row[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=ROOT / "backend/data/bite.db")
    parser.add_argument("--credentials", type=Path, default=ROOT / ".local/test-account-username.json")
    args = parser.parse_args()
    try:
        rotate(args.database, args.credentials)
    except (OSError, ValueError, sqlite3.Error):
        print("Rotation refused/unfinished. Inspect local state; no secret values printed.")
        return 1
    print("Dedicated demo password rotated; its sessions revoked; other accounts preserved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
