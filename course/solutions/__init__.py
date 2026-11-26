"""Reference solutions for every exercise, one module per chapter (s01_*.py ... s11_*.py).

These live outside the notebooks so they don't spoil the exercises. Each module defines `EXERCISES`,
a list of `Ex` objects. The test-suite proves that every solution passes its own check.
"""

import importlib
import pkgutil

from ..exercise import Ex

EXERCISES: dict[str, Ex] = {}

for _mod in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
    if _mod.name.startswith("s"):
        for _ex in importlib.import_module(f"{__name__}.{_mod.name}").EXERCISES:
            if _ex.id in EXERCISES:
                raise ValueError(f"duplicate exercise id {_ex.id}")
            EXERCISES[_ex.id] = _ex
