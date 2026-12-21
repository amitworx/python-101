"""Lets each topic folder's tests import that folder's own files.

Every topic folder is a small stand-alone program, and many of them have a file
called main.py. Before pytest reads a test file, this hook puts the test's own
folder first on the import path and forgets any same-named file imported from
another folder, so `from main import greeting` always means the main.py beside
the test. Readers never need to edit this file.
"""

import sys


def pytest_pycollect_makemodule(module_path, parent):
    folder = str(module_path.parent)
    for sibling in module_path.parent.glob("*.py"):
        loaded = sys.modules.get(sibling.stem)
        if loaded is not None and getattr(loaded, "__file__", None) != str(sibling):
            sys.modules.pop(sibling.stem)
    if folder in sys.path:
        sys.path.remove(folder)
    sys.path.insert(0, folder)
