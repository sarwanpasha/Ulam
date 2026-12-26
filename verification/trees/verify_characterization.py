#!/usr/bin/env python3
"""Verify the four base certificates and the constructive embedding.

The script checks K_{1,4}, H_1, S(1,2,3) and S(2,2,2), then builds and
verifies an optimal embedding of every free tree with 2 through 12 vertices
(986 trees).  Complete binary trees of small height are included as a
further check of the closed form.

Usage (from the repository root):
    python verification/trees/verify_characterization.py
    python verification/trees/verify_characterization.py --quick
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter, double_spider
from verification.optimal import (
    closed_form_nstar,
    complete_binary_tree,
    optimal_tree_embedding,
    verify_all_free_trees,
    verify_base_certificates,
    verify_tree_embedding,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="stop at m=9 instead of m=12")
    args = parser.parse_args()
    m_max = 9 if args.quick else 12

    print("=== Base certificates ===")
    for name, m, n in verify_base_certificates():
        print("  %s: m=%d, embedding into S_%d verified" % (name, m, n))

    print("\n=== Constructive embedding on all free trees m=2..%d ===" % m_max)
    t0 = time.time()
    summaries, total = verify_all_free_trees(m_max=m_max)
    for row in summaries:
        print(
            "m=%2d: %3d trees  (n*=m: %d, n*=m-1: %d)"
            % (row["m"], row["trees"], row["nstar_eq_m"], row["nstar_eq_m1"])
        )
    print("TOTAL VERIFIED: %d free trees in %.2fs" % (total, time.time() - t0))
    if not args.quick and total != 986:
        print("FAILED: expected 986 trees, got %d" % total)
        return 1

    print("\n=== Complete binary trees ===")
    h_max = 3 if args.quick else 5
    for h in range(1, h_max + 1):
        tree = complete_binary_tree(h)
        n_used, emb = verify_tree_embedding(tree)
        max_ds = 0
        for u in tree:
            for v in tree[u]:
                if u < v:
                    ds, _ = double_spider(tree, u, v)
                    max_ds = max(max_ds, closed_form_nstar(ds))
        print(
            "B_%d: |V|=%d, diam=%d, n*=%d, max n*(DS)=%d, gap=%d"
            % (h, len(tree), diameter(tree), n_used, max_ds, n_used - max_ds)
        )
        if n_used != closed_form_nstar(tree):
            print("FAILED on B_%d" % h)
            return 1
        del emb
    print("Characterization checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
