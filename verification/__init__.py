"""Verification helpers for the companion repository.

The modules in this package support the command-line scripts under
``verification/``.  They reuse the ``ulam`` library and add the constructive
tree embedding, the explicit F_p code families, and the hypercube embeddings
used to check the computational claims of the paper.
"""

from .common import lcs, lis, ulam_distance
from .optimal import (
    base_certificates,
    closed_form_nstar,
    construct_m_embedding,
    is_exception_m,
    optimal_tree_embedding,
    verify_all_free_trees,
)

__all__ = [
    "lcs",
    "lis",
    "ulam_distance",
    "base_certificates",
    "closed_form_nstar",
    "construct_m_embedding",
    "is_exception_m",
    "optimal_tree_embedding",
    "verify_all_free_trees",
]
