#!/usr/bin/env python3
"""Compare the closed-form classification with an optional embedding search.

By default the script only applies the proved obstruction that a path, and
certain diameter-(m-2) trees, need n* = m.  With --search it also tries to
embed the remaining trees into S_{m-1}; that search is exponential and is
not part of the fast master runner.

Usage (from the repository root):
    python verification/trees/classify_all.py
    python verification/trees/classify_all.py --search --m-max 7
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter, free_trees, max_degree
from verification.optimal import find_m_minus_1_embedding, is_exception_m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", action="store_true")
    parser.add_argument("--m-max", type=int, default=9)
    args = parser.parse_args()

    for m in range(4, args.m_max + 1):
        trees = free_trees(m)
        proven_m = 0
        yes = 0
        no = 0
        t0 = time.time()
        for tree in trees:
            if is_exception_m(tree):
                proven_m += 1
                continue
            if not args.search:
                yes += 1
                continue
            if find_m_minus_1_embedding(tree) is not None:
                yes += 1
            else:
                no += 1
                print(
                    "   search found no embedding: diam=%d Delta=%d"
                    % (diameter(tree), max_degree(tree))
                )
        print(
            "m=%d (%d trees, %.2fs): predicted n*=m: %d, remaining: %d, search-no: %d"
            % (m, len(trees), time.time() - t0, proven_m, yes, no)
        )
        if no:
            return 1
    print("Classification complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
