"""Tiny DSL for describing notebook content: md(), code(), example(), exercise()."""

from textwrap import dedent

SETUP_CELL = '''\
# Run this cell first: it loads the course helpers (works no matter where Jupyter was started).
import sys, pathlib
_root = next(p for p in [pathlib.Path.cwd(), *pathlib.Path.cwd().parents] if (p / "course").is_dir())
sys.path.insert(0, str(_root))
from course import *   # q, check, Sandbox, show_plan, timeit_query'''


def md(text: str) -> dict:
    return {"type": "md", "src": dedent(text).strip()}


def code(src: str) -> dict:
    return {"type": "code", "src": dedent(src).strip()}


def example(sql: str) -> dict:
    """A worked example: one query, run against playground.db, shown as a table."""
    return code(f'q("""\n{dedent(sql).strip()}\n""")')


def sandbox(src: str) -> dict:
    """A code cell that works on the Sandbox `sb` (a throw-away copy of the database)."""
    return code(src)


def exercise(ex_id: str, task: str, stub: str = "-- your SQL here", tip: str = "") -> list[dict]:
    """Task text + editable stub cell + test cell. The solution lives in course/solutions/."""
    var = "ex_" + ex_id.replace(".", "_")
    body = f"#### ✏️ Exercise {ex_id}\n\n{dedent(task).strip()}"
    if tip:
        body += f"\n\n*{tip}*"
    return [
        {"type": "md", "src": body},
        {"type": "code", "src": f'{var} = """\n{dedent(stub).strip()}\n"""'},
        {"type": "code", "src": f'check("{ex_id}", {var})'},
    ]


def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item
