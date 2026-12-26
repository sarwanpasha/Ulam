#!/usr/bin/env python3
"""Certificates that the double spiders H_k embed into S_{m-1}.

H_k is a path of length k with two pendant leaves at each end.  For k=1,2,3
the unused-symbol search finds an embedding quickly.  The constructive
algorithm covers every k.

Usage (from the repository root):
    python verification/trees/test_Hk.py
    python verification/trees/test_Hk.py --k-max 6
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter
from verification.optimal import find_m_minus_1_embedding, make_Hk, verify_tree_embedding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k-max", type=int, default=4)
    parser.add_argument("--search", action="store_true", help="also run the unused-symbol search")
    args = parser.parse_args()

    for k in range(1, args.k_max + 1):
        tree = make_Hk(k)
        n_used, _ = verify_tree_embedding(tree)
        print(
            "H_%d (m=%d, diam=%d): constructive n*=%d"
            % (k, len(tree), diameter(tree), n_used)
        )
        if n_used != len(tree) - 1:
            print("FAILED: H_k should have n*=m-1")
            return 1
        if args.search and k <= 3:
            t0 = time.time()
            emb = find_m_minus_1_embedding(tree)
            print("  search into S_%d: %s in %.2fs" % (len(tree) - 1, emb is not None, time.time() - t0))
            if emb is None:
                print("FAILED: search did not find the H_%d embedding" % k)
                return 1
    print("H_k checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
