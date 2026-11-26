"""Helpers used inside the notebooks: q(), Sandbox, show_plan(), timeit_query()."""

import sqlite3
import time
from contextlib import closing

import pandas as pd

from .db import connect_ro, fresh_copy

pd.set_option("display.max_rows", 40)
pd.set_option("display.width", 140)


def _to_df(cur: sqlite3.Cursor) -> pd.DataFrame:
    if cur.description is None:
        raise ValueError("This statement does not return rows. Use a Sandbox (sb.run) for INSERT/UPDATE/DELETE/CREATE.")
    cols = [d[0] for d in cur.description]
    # dtype=object keeps integers as integers (pandas would turn them into floats next to NULLs)
    return pd.DataFrame(cur.fetchall(), columns=cols, dtype=object)


def q(sql: str, params: tuple = ()) -> pd.DataFrame:
    """Run a read-only query against playground.db and return the result as a table."""
    with closing(connect_ro()) as conn:
        return _to_df(conn.execute(sql, params))


def _plan(conn: sqlite3.Connection, sql: str) -> list[str]:
    return [row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql)]


def _print_plan(lines: list[str]) -> None:
    for line in lines:
        print("  ->", line)


def _best_time_ms(conn: sqlite3.Connection, sql: str, repeat: int) -> float:
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        conn.execute(sql).fetchall()
        best = min(best, time.perf_counter() - start)
    return best * 1000


def show_plan(sql: str) -> None:
    """Print SQLite's query plan (read-only database). 'SCAN' = reads every row, 'SEARCH' = uses an index."""
    with closing(connect_ro()) as conn:
        _print_plan(_plan(conn, sql))


def timeit_query(sql: str, repeat: int = 3) -> None:
    """Print the best-of-N running time of a query on the read-only database."""
    with closing(connect_ro()) as conn:
        print(f"{_best_time_ms(conn, sql, repeat):8.2f} ms")


class Sandbox:
    """A throw-away, writable copy of the database that lives in memory.

    Use it in chapters that change data or structure. The real playground.db is never touched,
    and `Sandbox()` / `sb.reset()` always gives you a fresh copy.
    """

    def __init__(self) -> None:
        self.conn = fresh_copy()

    def reset(self) -> None:
        self.conn.close()
        self.conn = fresh_copy()
        print("Sandbox reset to a fresh copy of the database.")

    def q(self, sql: str, params: tuple = ()) -> pd.DataFrame:
        """Run a statement and show the rows it returns (SELECT, PRAGMA, or INSERT ... RETURNING)."""
        return _to_df(self.conn.execute(sql, params))

    def run(self, sql: str) -> None:
        """Run one or more statements that change data or structure."""
        before = self.conn.total_changes
        self.conn.executescript(sql)
        changed = self.conn.total_changes - before
        print(f"OK - {changed} row(s) changed." if changed else "OK")

    def try_run(self, sql: str) -> None:
        """Like run(), but prints the error instead of raising it. Handy to see constraints in action."""
        try:
            self.run(sql)
        except sqlite3.Error as err:
            print(f"Error ({type(err).__name__}): {err}")

    def plan(self, sql: str) -> None:
        _print_plan(_plan(self.conn, sql))

    def time(self, sql: str, repeat: int = 3) -> None:
        print(f"{_best_time_ms(self.conn, sql, repeat):8.2f} ms")
