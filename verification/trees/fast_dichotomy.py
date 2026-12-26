#!/usr/bin/env python3
"""Classify trees by whether they embed into S_{m-1}.

The constructive characterization decides n* in {m-1, m} without search.
With --search the script also runs the unused-symbol embedding search for
small m, which is an independent certificate when it succeeds.

Usage (from the repository root):
    python verification/trees/fast_dichotomy.py
    python verification/trees/fast_dichotomy.py --search
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import diameter, free_trees, max_degree
from verification.optimal import closed_form_nstar, find_m_minus_1_embedding, is_exception_m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", action="store_true", help="also search S_{m-1} for m<=7")
    parser.add_argument("--m-max", type=int, default=10)
    args = parser.parse_args()

    print("=== closed-form classification ===")
    for m in range(2, args.m_max + 1):
        trees = free_trees(m)
        in_m = []
        in_m1 = 0
        for idx, tree in enumerate(trees):
            if is_exception_m(tree):
                degs = tuple(sorted((len(tree[v]) for v in tree), reverse=True))
                in_m.append((idx, diameter(tree), max_degree(tree), degs))
            else:
                in_m1 += 1
            if closed_form_nstar(tree) not in (m - 1, m):
                print("FAILED: closed form outside {m-1,m}")
                return 1
        print("m=%d (%d trees): n*=m-1: %d, n*=m: %d" % (m, len(trees), in_m1, len(in_m)))
        for item in in_m:
            print("   n*=m: idx=%d diam=%d Delta=%d degs=%s" % item)

    if args.search:
        print("\n=== unused-symbol search into S_{m-1}, m=2..7 ===")
        for m in range(2, 8):
            t0 = time.time()
            yes = no = 0
            for tree in free_trees(m):
                found = find_m_minus_1_embedding(tree) is not None
                predicted = not is_exception_m(tree)
                if m == 2:
                    predicted = False
                if found:
                    yes += 1
                else:
                    no += 1
                if found != predicted and m >= 3:
                    print("FAILED search/closed-form mismatch at m=%d" % m)
                    return 1
            print("m=%d: search yes=%d no=%d (%.2fs)" % (m, yes, no, time.time() - t0))
    print("Fast dichotomy checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
