#!/usr/bin/env python3
"""Search random geodesics for a height-2 branch that preserves distances.

The Erdős–Szekeres inequality is used only to skip positions that cannot
support a height-2 branch in a diameter-tight embedding.

Usage (from the repository root):
    python verification/embeddings/exp5_branch_height2.py
"""

import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.core import single_moves
from verification.common import lcs, lds, lis
from verification.embeddings.exp3_two_leaves import random_geodesic


def attachable_at(path, k):
    n = len(path)
    diam = n - 1
    good = []
    for q in single_moves(path[k]):
        if lis(q) != n - k - 1 or lds(q) != k:
            continue
        if all(lcs(q, path[j]) == n - abs(j - k) - 1 for j in range(1, diam) if j != k):
            good.append(q)
    return good


def depth2_children(path, k, q1):
    n = len(path)
    diam = n - 1
    good = []
    for q2 in single_moves(q1):
        if lis(q2) != n - k - 2 or lds(q2) != k - 1:
            continue
        if lcs(q2, path[k]) != n - 2:
            continue
        if all(lcs(q2, path[j]) == n - abs(j - k) - 2 for j in range(1, diam) if j != k):
            good.append(q2)
    return good


def main():
    rng = random.Random(42)
    for n in (10, 11):
        diam = n - 1
        found_h2 = 0
        checked = 0
        for _ in range(40):
            path = random_geodesic(n, rng)
            if path is None:
                continue
            for k in range(3, diam - 2):
                if (n - k - 2) * (k - 1) < n:
                    continue
                for q1 in attachable_at(path, k):
                    checked += 1
                    if depth2_children(path, k, q1):
                        found_h2 += 1
        print("n=%d (D=%d): checked %d first-level leaves -> found_h2=%d" % (n, diam, checked, found_h2))
    print("Height-2 branch experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
