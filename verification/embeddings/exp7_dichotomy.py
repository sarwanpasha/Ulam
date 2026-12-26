#!/usr/bin/env python3
"""Classify every free tree by the dichotomy n* in {m-1, m}.

This is the closed-form version of the earlier unused-symbol search.  The
search itself remains available from ``verification/trees/fast_dichotomy.py
--search``.

Usage (from the repository root):
    python verification/embeddings/exp7_dichotomy.py
    python verification/embeddings/exp7_dichotomy.py --m-max 12
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import canonical_form, diameter, free_trees
from verification.optimal import closed_form_nstar, is_exception_m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m-max", type=int, default=10)
    args = parser.parse_args()
    for m in range(4, args.m_max + 1):
        counts = {"m-1": 0, "m": 0}
        exceptions = []
        for tree in free_trees(m):
            ns = closed_form_nstar(tree)
            if ns == m:
                counts["m"] += 1
                exceptions.append((canonical_form(tree), diameter(tree)))
            elif ns == m - 1:
                counts["m-1"] += 1
            else:
                print("FAILED: unexpected n*=%d" % ns)
                return 1
            if is_exception_m(tree) != (ns == m):
                print("FAILED: exception predicate disagrees with n*")
                return 1
        print("m=%d (%d trees): %s" % (m, len(free_trees(m)), counts))
        for item in exceptions:
            print("   n*=m:", item)
    print("Dichotomy census complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
