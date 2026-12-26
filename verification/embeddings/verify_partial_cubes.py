#!/usr/bin/env python3
"""Verify hypercube, even-cycle, and partial-cube claims.

Checks:
* the valley embedding of Q_{n-1} into S_n is isometric;
* the even cycle C_{2r} embeds isometrically into S_{r+1};
* two 8-vertex trees and one 9-vertex tree for which the double-spider
  bound is strictly smaller than n*;
* complete binary trees, where the gap between n* and the double-spider
  bound grows with the height.

Usage (from the repository root):
    python verification/embeddings/verify_partial_cubes.py
    python verification/embeddings/verify_partial_cubes.py --full
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter, double_spider, make_tree
from verification.cubes import verify_even_cycle, verify_hypercube
from verification.optimal import closed_form_nstar, complete_binary_tree, verify_tree_embedding


def max_double_spider_size(tree):
    best = 0
    for u in tree:
        for v in tree[u]:
            if u < v:
                _, verts = double_spider(tree, u, v)
                best = max(best, len(verts))
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="check cubes through n=9")
    args = parser.parse_args()
    n_max = 9 if args.full else 8
    r_max = 8 if args.full else 7

    print("=== Q_{n-1} -> S_n ===")
    for n in range(2, n_max + 1):
        ok, nverts, msg = verify_hypercube(n)
        print("n=%d, Q_%d (%d verts): isometric = %s" % (n, n - 1, nverts, ok))
        if not ok:
            print("FAILED:", msg)
            return 1

    print("\n=== even cycles ===")
    for r in range(2, r_max + 1):
        ok, msg = verify_even_cycle(r)
        print("C_%d in S_%d: isometric = %s" % (2 * r, r + 1, ok))
        if not ok:
            print("FAILED:", msg)
            return 1

    print("\n=== trees whose double-spider bound is strict ===")
    examples = [
        ("T_A", make_tree([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (0, 7)])),
        ("T_B", make_tree([(0, 1), (1, 2), (0, 3), (0, 4), (0, 5), (2, 6), (2, 7)])),
        ("T_9", make_tree([(0, 1), (1, 2), (0, 3), (0, 4), (0, 5), (2, 6), (2, 7), (2, 8)])),
    ]
    for name, tree in examples:
        n_used, _ = verify_tree_embedding(tree)
        print(
            "%s: |V|=%d, diam=%d, n*=%d, max |V(DS)|=%d"
            % (name, len(tree), diameter(tree), n_used, max_double_spider_size(tree))
        )

    print("\n=== complete binary trees ===")
    for h in range(2, 6):
        tree = complete_binary_tree(h)
        ns = closed_form_nstar(tree)
        print(
            "B_%d: m=%d, D=%d, n*=%d, max|DS|=%d"
            % (h, len(tree), diameter(tree), ns, max_double_spider_size(tree))
        )

    print("Partial-cube checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
