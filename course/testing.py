"""check(): grades a student's SQL against the reference solution for an exercise."""

from __future__ import annotations

import re
import sqlite3
from contextlib import closing

from .db import connect_ro, fresh_copy
from .exercise import Ex

_COMMENTS = re.compile(r"--[^\n]*|/\*.*?\*/", re.S)


def strip_comments(sql: str) -> str:
    return _COMMENTS.sub("", sql).strip()


def _get(ex_id: str) -> Ex:
    from .solutions import EXERCISES

    if ex_id not in EXERCISES:
        raise KeyError(f"Unknown exercise id {ex_id!r}")
    return EXERCISES[ex_id]


def solution_sql(ex_id: str) -> str:
    """The reference solution (used by the test-suite to prove every exercise is solvable)."""
    return _get(ex_id).solution


# ----------------------------------------------------------------------------------------
# result comparison for SELECT exercises
# ----------------------------------------------------------------------------------------
def _norm(value):
    if isinstance(value, float):
        return round(value, 6)
    return value


def _norm_rows(rows):
    return [tuple(_norm(v) for v in row) for row in rows]


def _sort_key(row):
    return tuple((v is None, type(v).__name__, str(v)) for v in row)


def _fmt(row) -> str:
    return "(" + ", ".join("NULL" if v is None else repr(v) for v in row) + ")"


def _run_select(conn: sqlite3.Connection, sql: str):
    cur = conn.execute(sql)
    if cur.description is None:
        raise sqlite3.ProgrammingError("this statement does not return rows - write a SELECT")
    return [d[0] for d in cur.description], cur.fetchall()


def _compare(ex: Ex, got_cols, got_rows, want_cols, want_rows) -> str | None:
    if len(got_cols) != len(want_cols):
        return (f"Your query returns {len(got_cols)} column(s) ({', '.join(got_cols)}), "
                f"but {len(want_cols)} are expected ({', '.join(want_cols)}).")
    if ex.columns and [c.lower() for c in got_cols] != [c.lower() for c in want_cols]:
        return f"Column names should be {list(want_cols)} but yours are {list(got_cols)}. Use AS to rename a column."

    got, want = _norm_rows(got_rows), _norm_rows(want_rows)
    if len(got) != len(want):
        extra = ""
        if len(got) > len(want):
            extra = " Too many rows: is a filter missing, or are duplicates not removed?"
        elif got:
            extra = " Too few rows: is a filter too strict, or a join dropping rows?"
        return f"Expected {len(want)} row(s) but your query returned {len(got)}.{extra}"

    if ex.ordered:
        for i, (g, w) in enumerate(zip(got, want), start=1):
            if g != w:
                return f"Row {i} differs. Expected {_fmt(w)} but got {_fmt(g)}. (Row order matters here.)"
        return None

    if sorted(got, key=_sort_key) == sorted(want, key=_sort_key):
        return None
    got_set, want_set = set(got), set(want)
    missing = [r for r in want if r not in got_set]
    unexpected = [r for r in got if r not in want_set]
    if missing:
        return f"Right number of rows, but the values differ. Expected a row like {_fmt(missing[0])} which is missing from your result."
    if unexpected:
        return f"Right number of rows, but the values differ. Your result has {_fmt(unexpected[0])} which should not be there."
    return "Same rows, but the duplicate counts differ."


# ----------------------------------------------------------------------------------------
# public API
# ----------------------------------------------------------------------------------------
def grade(ex_id: str, student_sql: str) -> tuple[str, str]:
    """Returns (status, message) with status one of 'pass', 'fail', 'todo'."""
    ex = _get(ex_id)
    if not strip_comments(student_sql):
        return "todo", "Not attempted yet - write your SQL in the cell above and run it again."

    for pattern, message in ex.require:
        if not re.search(pattern, student_sql, re.I | re.S):
            return "fail", message

    if ex.kind == "query":
        try:
            with closing(connect_ro()) as conn:
                want_cols, want_rows = _run_select(conn, ex.solution)
                got_cols, got_rows = _run_select(conn, student_sql)
        except sqlite3.Error as err:
            return "fail", f"SQLite reports an error: {err}"
        problem = _compare(ex, got_cols, got_rows, want_cols, want_rows)
    else:
        conn = fresh_copy()
        try:
            if ex.setup:
                conn.executescript(ex.setup)
            try:
                conn.executescript(student_sql)
            except sqlite3.Error as err:
                return "fail", f"SQLite reports an error: {err}"
            try:
                problem = ex.verify(conn, student_sql) if ex.verify else None
            except sqlite3.Error as err:
                problem = f"Could not check your result: {err}"
        finally:
            conn.close()

    if problem:
        return "fail", problem + (f"\n   Hint: {ex.hint}" if ex.hint else "")
    return "pass", "Correct!"


def check(ex_id: str, student_sql: str) -> None:
    """Grade one exercise and print the verdict. Never raises, so 'Run All' always works."""
    status, message = grade(ex_id, student_sql)
    icon = {"pass": "✅", "fail": "❌", "todo": "⬜"}[status]
    print(f"{icon} Exercise {ex_id}: {message}")
