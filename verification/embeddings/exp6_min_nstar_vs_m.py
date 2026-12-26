#!/usr/bin/env python3
"""Check that no tree on m vertices has n* <= m-2.

The closed form already implies n*(T) is m-1 or m.  This script records
that census for every free tree through a chosen size.

Usage (from the repository root):
    python verification/embeddings/exp6_min_nstar_vs_m.py
    python verification/embeddings/exp6_min_nstar_vs_m.py --m-max 12
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import free_trees
from verification.optimal import closed_form_nstar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m-max", type=int, default=10)
    args = parser.parse_args()
    for m in range(4, args.m_max + 1):
        counts = {"m-1": 0, "m": 0, "other": 0}
        for tree in free_trees(m):
            ns = closed_form_nstar(tree)
            if ns == m - 1:
                counts["m-1"] += 1
            elif ns == m:
                counts["m"] += 1
            else:
                counts["other"] += 1
        print("m=%d (%d trees): n*=m-1: %d, n*=m: %d, other: %d" % (
            m, len(free_trees(m)), counts["m-1"], counts["m"], counts["other"]
        ))
        if counts["other"]:
            print("FAILED: found a tree with n* outside {m-1, m}")
            return 1
    print("Minimum-n* census complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
