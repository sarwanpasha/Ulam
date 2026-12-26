#!/usr/bin/env python3
"""Look for geodesics whose LIS/LDS pivot changes along the path.

A pivot of a permutation with LIS + LDS = n+1 is a value whose deletion
drops both LIS and LDS by 1.  The script samples geodesics and counts how
often two distinct pivots appear.

Usage (from the repository root):
    python verification/embeddings/exp4_pivots.py
"""

import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lds, lis
from verification.embeddings.exp3_two_leaves import random_geodesic


def pivots(perm):
    length = lis(perm)
    dec = lds(perm)
    out = []
    for i, x in enumerate(perm):
        sub = perm[:i] + perm[i + 1 :]
        if lis(sub) == length - 1 and lds(sub) == dec - 1:
            out.append(x)
    return out


def main():
    rng = random.Random(7)
    for n in (6, 7, 8, 9):
        changes = 0
        trials = 80
        for _ in range(trials):
            path = random_geodesic(n, rng)
            if path is None:
                continue
            seen = set()
            for k in range(1, n - 1):
                seen.update(pivots(path[k]))
            if len(seen) >= 2:
                changes += 1
        print("n=%d: geodesics with >=2 distinct pivots = %d/%d" % (n, changes, trials))
    print("Pivot experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
