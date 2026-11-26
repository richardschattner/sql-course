"""Run every notebook headless: once unsolved (must not crash, exercises say 'todo'),
and once with the reference solutions pasted into the exercise cells (every exercise must pass)."""

import copy
import re
from pathlib import Path

import nbformat
import pytest
from nbclient import NotebookClient

from course.solutions import EXERCISES
from course.testing import solution_sql

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted((ROOT / "notebooks").glob("*.ipynb"))
STUB = re.compile(r'^ex_(\d+)_(\d+) = """')


def _run(nb):
    client = NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}})
    client.execute()
    return nb


def _output_text(nb) -> str:
    out = []
    for cell in nb.cells:
        for o in cell.get("outputs", []):
            out.append(o.get("text", ""))
    return "".join(out)


def _exercise_ids(nb):
    ids = []
    for cell in nb.cells:
        m = STUB.match(cell.source)
        if m:
            ids.append(f"{m.group(1)}.{m.group(2)}")
    return ids


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_runs_unsolved(path):
    nb = _run(nbformat.read(path, as_version=4))
    text = _output_text(nb)
    ids = _exercise_ids(nb)
    assert ids, "notebook has no exercises"
    assert text.count("⬜") == len(ids), "every untouched exercise should report 'not attempted'"
    assert "❌" not in text and "✅" not in text


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_runs_solved(path):
    nb = nbformat.read(path, as_version=4)
    solved = copy.deepcopy(nb)
    for cell in solved.cells:
        m = STUB.match(cell.source)
        if m:
            ex_id = f"{m.group(1)}.{m.group(2)}"
            assert ex_id in EXERCISES, f"notebook exercise {ex_id} has no reference solution"
            var = f"ex_{m.group(1)}_{m.group(2)}"
            cell.source = f'{var} = """\n{solution_sql(ex_id)}\n"""'
    _run(solved)
    text = _output_text(solved)
    ids = _exercise_ids(nb)
    assert text.count("✅") == len(ids), text
    assert "❌" not in text


def test_every_solution_is_used_by_a_notebook():
    used = {i for p in NOTEBOOKS for i in _exercise_ids(nbformat.read(p, as_version=4))}
    assert used == set(EXERCISES), f"unused solutions: {set(EXERCISES) - used}, missing: {used - set(EXERCISES)}"
