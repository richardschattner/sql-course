"""Build playground.db from schema.sql and seed.py.

Usage: uv run python build_db.py
"""

import sqlite3
from pathlib import Path

from seed import seed

ROOT = Path(__file__).parent
DB_PATH = ROOT / "playground.db"


def build(db_path: Path = DB_PATH) -> Path:
    db_path.unlink(missing_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript((ROOT / "schema.sql").read_text())
    seed(conn)
    conn.commit()
    conn.close()
    return db_path


if __name__ == "__main__":
    path = build()
    conn = sqlite3.connect(path)
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        n = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"{name:20} {n:>8} rows")
    print("integrity:", conn.execute("PRAGMA integrity_check").fetchone()[0])
    print("fk violations:", len(conn.execute("PRAGMA foreign_key_check").fetchall()))
