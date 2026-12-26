#!/usr/bin/env python3
"""Inspect the optimal n=6, ell=2, d=3 code and a few transposition pairs.

The 11-word code is the output of the exact solver ``ulam_clique 6 2 3 1``.
The second half of the script records that swapping two distant values is
not by itself a valid constant-weight construction: several pairs of
transpositions have LCS larger than the target.

Usage (from the repository root):
    python verification/codes/analyze.py
"""

import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs, lis

CODE6 = [
    [2, 4, 3, 1, 5, 6],
    [1, 4, 5, 3, 2, 6],
    [3, 1, 2, 4, 6, 5],
    [1, 2, 5, 6, 4, 3],
    [2, 1, 3, 6, 4, 5],
    [3, 4, 2, 5, 1, 6],
    [1, 6, 5, 2, 3, 4],
    [1, 3, 5, 4, 6, 2],
    [5, 4, 1, 2, 3, 6],
    [6, 1, 4, 2, 3, 5],
    [2, 5, 3, 4, 6, 1],
]


def defects(perm):
    n = len(perm)
    length = lis(perm)
    out = []
    for sub in combinations(range(n), length):
        vals = [perm[i] for i in sub]
        if all(vals[k] < vals[k + 1] for k in range(length - 1)):
            kept = set(vals)
            out.append(tuple(sorted(set(range(1, n + 1)) - kept)))
    return out


def transposition(n, u, v):
    perm = list(range(1, n + 1))
    perm[u - 1], perm[v - 1] = perm[v - 1], perm[u - 1]
    return perm


def main():
    print("=== n=6, ell=2, d=3 optimal code (size 11) ===")
    words = [tuple(w) for w in CODE6]
    for perm in words:
        print("  %s  LIS=%d  defects=%s" % (list(perm), lis(perm), defects(perm)))
        if lis(perm) != 4:
            print("FAILED: wrong weight")
            return 1
    for a, b in combinations(words, 2):
        if lcs(a, b) > 3:
            print("FAILED: pair too close", a, b, lcs(a, b))
            return 1
    print("  all pairs have LCS <= 3")

    print("\n=== Transpositions (u, v) for n=10 ===")
    n = 10
    for u, v, w in [(1, 4, 8), (1, 5, 9), (2, 5, 8)]:
        p1 = transposition(n, u, v)
        p2 = transposition(n, u, w)
        print(
            "  (%d,%d) vs (%d,%d): LIS=%d,%d  LCS=%d (need <= %d)"
            % (u, v, u, w, lis(p1), lis(p2), lcs(p1, p2), n - 3)
        )
    print("Analysis complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
