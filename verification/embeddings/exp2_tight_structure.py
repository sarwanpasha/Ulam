#!/usr/bin/env python3
"""Inspect diameter-tight embeddings of a path with one extra leaf.

The constructive algorithm supplies an embedding of each example into
S_{n*(T)}.  The older single-move search is retained only as an optional
certificate for the smallest instances.

Usage (from the repository root):
    python verification/embeddings/exp2_tight_structure.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import make_tree
from verification.optimal import closed_form_nstar, verify_tree_embedding


def make_path_with_leaves(diam, attachments):
    edges = [(i, i + 1) for i in range(diam)]
    nxt = diam + 1
    for k, height in attachments:
        prev = k
        for _ in range(height):
            edges.append((prev, nxt))
            prev = nxt
            nxt += 1
    return make_tree(edges)


def main():
    print("=== Single-leaf trees on a diameter path ===")
    for diam, att in [(5, [(2, 1)]), (6, [(2, 1)]), (6, [(3, 1)]), (7, [(3, 1)])]:
        tree = make_path_with_leaves(diam, att)
        n_used, emb = verify_tree_embedding(tree)
        print("D=%d, att=%s, n*=%d (closed form %d)" % (diam, att, n_used, closed_form_nstar(tree)))
        for v in sorted(emb):
            print("  v=%d: %s" % (v, emb[v]))

    print("\n=== Two-leaf and height-2 examples ===")
    for diam, att in [(8, [(3, 1), (5, 1)]), (8, [(4, 1), (4, 1)]), (9, [(4, 2)])]:
        tree = make_path_with_leaves(diam, att)
        n_used, _ = verify_tree_embedding(tree)
        print("D=%d, att=%s: |V|=%d, n*=%d" % (diam, att, len(tree), n_used))
    print("Tight-structure inspection complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
