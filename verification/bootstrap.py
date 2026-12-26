"""Locate the repository root and make the ``ulam`` package importable."""

import os
import sys


def repo_root(from_file):
    """Return the repository root, given a script path inside the repository."""
    here = os.path.dirname(os.path.abspath(from_file))
    # Scripts live in verification/, verification/codes/, verification/trees/,
    # verification/embeddings/, or verification/solvers/.
    for _ in range(4):
        if os.path.isdir(os.path.join(here, "ulam")) and os.path.isfile(
            os.path.join(here, "README.md")
        ):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    raise RuntimeError("could not locate the repository root from the script path")


def setup(from_file):
    """Insert the repository root on ``sys.path`` and return that root."""
    root = repo_root(from_file)
    if root not in sys.path:
        sys.path.insert(0, root)
    return root
