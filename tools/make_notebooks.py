"""Generate notebooks/*.ipynb from the content modules in tools/content/.

Usage: uv run python tools/make_notebooks.py
"""

import importlib
import pkgutil
import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import content  # noqa: E402  (tools/content package)
from nbspec import SETUP_CELL, flatten  # noqa: E402


def build_notebook(module) -> nbformat.NotebookNode:
    cells = list(flatten(module.CELLS))
    nb_cells = []
    for i, cell in enumerate(cells):
        make = new_markdown_cell if cell["type"] == "md" else new_code_cell
        nb_cells.append(make(cell["src"]))
        if i == 0:  # the setup cell goes right after the chapter intro
            nb_cells.append(new_code_cell(SETUP_CELL))
    for i, c in enumerate(nb_cells):
        c["id"] = f"c{i:03d}"  # stable ids -> clean diffs when regenerating
    nb = new_notebook(cells=nb_cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nbformat.validate(nb)
    return nb


def main() -> None:
    out = ROOT / "notebooks"
    out.mkdir(exist_ok=True)
    names = sorted(m.name for m in pkgutil.iter_modules(content.__path__) if m.name.startswith("ch"))
    if sys.argv[1:]:  # optional filter: `make_notebooks.py 02 03` builds only chapters 02 and 03
        names = [n for n in names if n[2:4] in sys.argv[1:]]
    for name in names:
        module = importlib.import_module(f"content.{name}")
        path = out / f"{name[2:]}.ipynb"
        nbformat.write(build_notebook(module), path)
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
