"""Connections to the playground database."""

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "playground.db"


def ensure_db() -> None:
    """Build playground.db on first use."""
    if not DB_PATH.exists():
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from build_db import build

        print("Building playground.db (one-time, takes a second)...")
        build()


def connect_ro() -> sqlite3.Connection:
    """Read-only connection to the real database file. Writes raise an error."""
    ensure_db()
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def fresh_copy() -> sqlite3.Connection:
    """A private, writable, in-memory copy of the database (autocommit, foreign keys ON)."""
    ensure_db()
    src = connect_ro()
    dst = sqlite3.connect(":memory:", isolation_level=None)
    src.backup(dst)
    src.close()
    dst.execute("PRAGMA foreign_keys = ON")
    return dst
