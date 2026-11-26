"""Exercise definition plus small helpers for writing `verify` functions."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Callable

from .db import connect_ro


@dataclass
class Ex:
    """One exercise.

    kind="query": the student's SELECT runs on the read-only database and its rows are compared
                  with the rows of `solution`.
    kind="state": the student's SQL script runs on a fresh in-memory copy (after `setup`), then
                  `verify(conn, student_sql)` inspects the result. It returns None on success,
                  or a message that explains what is wrong.
    """

    id: str
    solution: str
    kind: str = "query"
    ordered: bool = False  # query kind: row order matters
    columns: bool = False  # query kind: column names must match too
    setup: str = ""  # state kind: SQL run before the student's SQL
    verify: Callable[[sqlite3.Connection, str], str | None] | None = None
    require: tuple = ()  # ((regex, message), ...): student's SQL must match each regex
    hint: str = ""


# ----------------------------------------------------------------------------------------
# helpers for verify functions
# ----------------------------------------------------------------------------------------
def try_stmt(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> Exception | None:
    """Run a statement inside a savepoint that is always rolled back. Returns the error, or None."""
    conn.execute("SAVEPOINT chk")
    try:
        conn.execute(sql, params)
        return None
    except sqlite3.Error as err:
        return err
    finally:
        conn.execute("ROLLBACK TO chk")
        conn.execute("RELEASE chk")


def expect_ok(conn: sqlite3.Connection, sql: str, what: str = "") -> str | None:
    err = try_stmt(conn, sql)
    if err is not None:
        return f"{what or sql} should work, but SQLite says: {err}"
    return None


def expect_integrity_error(conn: sqlite3.Connection, sql: str, what: str) -> str | None:
    err = try_stmt(conn, sql)
    if err is None:
        return f"{what} should have been rejected, but it was accepted."
    if not isinstance(err, sqlite3.IntegrityError):
        return f"{what}: expected a constraint error but got: {err}"
    return None


def first_problem(*results: str | None) -> str | None:
    """Return the first non-None message (so verify functions can chain several checks)."""
    for r in results:
        if r:
            return r
    return None


def tables(conn: sqlite3.Connection) -> set[str]:
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def columns(conn: sqlite3.Connection, table: str) -> dict[str, tuple]:
    """{column name: (cid, name, type, notnull, default, pk)} for a table ({} if it does not exist)."""
    return {r[1]: r for r in conn.execute(f"PRAGMA table_info({table})")}


def scalar(conn: sqlite3.Connection, sql: str, params: tuple = ()):
    row = conn.execute(sql, params).fetchone()
    return row[0] if row else None


def plan(conn: sqlite3.Connection, sql: str) -> list[str]:
    return [r[3] for r in conn.execute("EXPLAIN QUERY PLAN " + sql)]


def baseline_scalar(sql: str, params: tuple = ()):
    """Run a query against the untouched original database (to compare 'before' with 'after')."""
    conn = connect_ro()
    try:
        return scalar(conn, sql, params)
    finally:
        conn.close()


def baseline_rows(sql: str) -> list[tuple]:
    conn = connect_ro()
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()
