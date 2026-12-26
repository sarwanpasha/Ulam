#!/usr/bin/env python3
"""Compare actual and required LCS for pairs of attachable leaves.

For random geodesics the script records actual_LCS - required_LCS for every
pair of candidate leaves.  Positive values mean the two leaves are closer
than the tree distance requires.

Usage (from the repository root):
    python verification/embeddings/exp3b_leaf_diffs.py
"""

import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs
from verification.embeddings.exp3_two_leaves import attachable_leaves, random_geodesic


def main():
    rng = random.Random(123)
    for n in (7, 8, 9):
        diffs = {}
        for _ in range(80):
            path = random_geodesic(n, rng)
            if path is None:
                continue
            att = attachable_leaves(path)
            leaves = [(k, q) for k, qs in att.items() for q in qs]
            for i in range(len(leaves)):
                for j in range(i + 1, len(leaves)):
                    k1, q1 = leaves[i]
                    k2, q2 = leaves[j]
                    required = n - (abs(k1 - k2) + 2)
                    delta = lcs(q1, q2) - required
                    diffs[delta] = diffs.get(delta, 0) + 1
        print("n=%d: actual_lcs - req_lcs distribution: %s" % (n, sorted(diffs.items())))
    print("Leaf-difference experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
