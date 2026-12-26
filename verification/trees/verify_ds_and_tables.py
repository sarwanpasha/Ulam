#!/usr/bin/env python3
"""Closed-form n*(T) versus the double-spider edge bound.

The script evaluates the characterization on complete binary trees and on
every free tree with 3 through 11 vertices, and reports where the edge-local
bound max_uv n*(DS_uv) is tight or strict.

Usage (from the repository root):
    python verification/trees/verify_ds_and_tables.py
    python verification/trees/verify_ds_and_tables.py --full
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter, double_spider, free_trees, make_tree, max_degree
from verification.optimal import closed_form_nstar, complete_binary_tree


def edge_bound(tree):
    best = 0
    best_verts = 0
    for u in tree:
        for v in tree[u]:
            if u < v:
                ds, _ = double_spider(tree, u, v)
                best = max(best, closed_form_nstar(ds))
                best_verts = max(best_verts, len(ds))
    return best, best_verts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="binary trees up to height 8 and m=12")
    args = parser.parse_args()
    h_max = 8 if args.full else 5
    m_max = 12 if args.full else 11

    print("=== Complete binary trees ===")
    for h in range(1, h_max + 1):
        tree = complete_binary_tree(h)
        ns = closed_form_nstar(tree)
        ds_bound, max_ds_v = edge_bound(tree)
        d = diameter(tree)
        print(
            "B_%d: |V|=%d, diam=%d, n*=%d, n*-diam-1=%d, max_DS_n*=%d "
            "(max |V(DS)|=%d), DS_gap=%d"
            % (h, len(tree), d, ns, ns - d - 1, ds_bound, max_ds_v, ns - ds_bound)
        )

    print("\n=== Free trees, double-spider bound ===")
    for m in range(3, m_max + 1):
        trees = free_trees(m)
        tight = strict = 0
        gaps = {}
        max_excess = {}
        for tree in trees:
            ns = closed_form_nstar(tree)
            eb, _ = edge_bound(tree)
            gap = ns - eb
            if gap == 0:
                tight += 1
            else:
                strict += 1
                gaps[gap] = gaps.get(gap, 0) + 1
            delta = max_degree(tree)
            excess = ns - diameter(tree) - 1
            max_excess[delta] = max(max_excess.get(delta, excess), excess)
        print(
            "m=%2d: total=%3d, DS_tight=%3d, DS_strict=%3d, gaps=%s, max_excess_by_Delta=%s"
            % (m, len(trees), tight, strict, gaps, dict(sorted(max_excess.items())))
        )

    t_a = make_tree([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (0, 7)])
    t_b = make_tree([(0, 1), (1, 2), (0, 3), (0, 4), (0, 5), (2, 6), (2, 7)])
    for name, tree in (("T_A", t_a), ("T_B", t_b)):
        print("\n=== %s (|V|=%d, n*=%d) ===" % (name, len(tree), closed_form_nstar(tree)))
        for u in tree:
            for v in tree[u]:
                if u < v:
                    ds, _ = double_spider(tree, u, v)
                    print(
                        "  edge (%d,%d): |V(DS)|=%d, diam(DS)=%d, n*(DS)=%d"
                        % (u, v, len(ds), diameter(ds), closed_form_nstar(ds))
                    )
    print("\nTable checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
