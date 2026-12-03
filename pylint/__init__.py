# Licensed under the GPL: https://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# For details: https://github.com/PyCQA/pylint/blob/main/LICENSE
# Copyright (c) https://github.com/PyCQA/pylint/blob/main/CONTRIBUTORS.txt

from __future__ import annotations

__all__ = [
    "__version__",
    "version",
    "modify_sys_path",
    "run_pylint",
    "run_epylint",
    "run_symilar",
    "run_pyreverse",
]

import os
import sys
from collections.abc import Sequence
from typing import NoReturn

from pylint.__pkginfo__ import __version__

# pylint: disable=import-outside-toplevel


def run_pylint(argv: Sequence[str] | None = None) -> None:
    """Run pylint.

    argv can be a sequence of strings normally supplied as arguments on the command line
    """
    from pylint.lint import Run as PylintRun

    try:
        PylintRun(argv or sys.argv[1:])
    except KeyboardInterrupt:
        sys.exit(1)


def _run_pylint_config(argv: Sequence[str] | None = None) -> None:
    """Run pylint-config.

    argv can be a sequence of strings normally supplied as arguments on the command line
    """
    from pylint.lint.run import _PylintConfigRun

    _PylintConfigRun(argv or sys.argv[1:])


def run_epylint(argv: Sequence[str] | None = None) -> NoReturn:
    """Run epylint.

    argv can be a list of strings normally supplied as arguments on the command line
    """
    from pylint.epylint import Run as EpylintRun

    EpylintRun(argv)


def run_pyreverse(argv: Sequence[str] | None = None) -> NoReturn:  # type: ignore[misc]
    """Run pyreverse.

    argv can be a sequence of strings normally supplied as arguments on the command line
    """
    from pylint.pyreverse.main import Run as PyreverseRun

    PyreverseRun(argv or sys.argv[1:])


def run_symilar(argv: Sequence[str] | None = None) -> NoReturn:
    """Run symilar.

    argv can be a sequence of strings normally supplied as arguments on the command line
    """
    from pylint.checkers.similar import Run as SimilarRun

    SimilarRun(argv or sys.argv[1:])


def modify_sys_path() -> None:
    """Modify sys path for execution as Python module.

    Strip out the current working directory from sys.path.
    Having the working directory in `sys.path` means that `pylint` might
    inadvertently import user code from modules having the same name as
    stdlib or pylint's own modules.
    CPython issue: https://bugs.python.org/issue33053

    - Remove the first entry if it is the current working directory (or an alias for it).
      When executed with ``-m``, this is usually ``""``.
    - Remove the working directory from the second and third entries
      if PYTHONPATH includes a ":" at the beginning or the end.
      https://github.com/PyCQA/pylint/issues/3636
      Don't remove it if PYTHONPATH contains the cwd or '.' as the entry will
      only be added once.
    - Don't remove the working directory from the rest. It will be included
      if pylint is installed in an editable configuration (as the last item).
      https://github.com/PyCQA/pylint/issues/4161
    """
    env_pythonpath = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()

    def _is_cwd_path(entry: str) -> bool:
        if entry in ("", "."):
            return True
        # Compare normalized absolute paths. We avoid os.path.samefile here
        # since sys.path entries might not exist on disk (e.g. zipimport).
        try:
            return os.path.normcase(os.path.abspath(entry)) == os.path.normcase(cwd)
        except OSError:
            return False

    def _pop_if_cwd(indices: tuple[int, ...]) -> None:
        """Pop the first sys.path entry at one of `indices` if it is CWD-like."""
        for idx in indices:
            if len(sys.path) > idx and _is_cwd_path(sys.path[idx]):
                sys.path.pop(idx)
                return

    # Usual case is sys.path[0] ("" or cwd). If something prepends sys.path[0],
    # try sys.path[1] as well to still remove the CWD entry without removing
    # the prepended path.
    _pop_if_cwd((0, 1))

    if env_pythonpath.startswith(":") and env_pythonpath not in (f":{cwd}", ":."):
        # PYTHONPATH starting with ":" inserts an empty (CWD) entry near the front.
        _pop_if_cwd((0, 1))
    elif env_pythonpath.endswith(":") and env_pythonpath not in (f"{cwd}:", ".:"):
        # PYTHONPATH ending with ":" inserts an empty (CWD) entry near the front.
        _pop_if_cwd((1, 2))


version = __version__
