#!/usr/bin/env python3
"""Search random geodesics in S_n for two attachable leaves.

A geodesic from the identity to the reverse identity is grown by single
relocations.  The script counts how often one or two leaves can be attached
while preserving tree distances.  This is an exploratory census, not a
proof of non-existence.

Usage (from the repository root):
    python verification/embeddings/exp3_two_leaves.py
    python verification/embeddings/exp3_two_leaves.py --full
"""

import argparse
import os
import random
import sys
from itertools import permutations

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.core import identity, single_moves
from verification.common import lcs, lds, lis


def attachable_leaves(path):
    diam = len(path) - 1
    n = diam + 1
    attach = {}
    for k in range(2, diam - 1):
        good = []
        for q in single_moves(path[k]):
            if lis(q) != n - k - 1 or lds(q) != k:
                continue
            if all(
                lcs(q, path[j]) == n - abs(j - k) - 1
                for j in range(1, diam)
                if j != k
            ):
                good.append(q)
        if good:
            attach[k] = good
    return attach


def random_geodesic(n, rng):
    perm = identity(n)
    path = [perm]
    for k in range(1, n):
        cands = []
        for q in single_moves(perm):
            if lis(q) == n - k and lds(q) == k + 1:
                if all(lcs(q, path[j]) == n - (k - j) for j in range(1, k)):
                    cands.append(q)
        if not cands:
            return None
        perm = rng.choice(cands)
        path.append(perm)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    n = 6
    cands_v2 = [p for p in permutations(range(1, n + 1)) if lis(p) == 4 and lds(p) == 3]
    cands_w = [p for p in permutations(range(1, n + 1)) if lis(p) == 3 and lds(p) == 2]
    print("S_6: |LIS=4,LDS=3| = %d, |LIS=3,LDS=2| = %d" % (len(cands_v2), len(cands_w)))

    rng = random.Random(42)
    ns = [6, 7, 8] if not args.full else [6, 7, 8, 9, 10]
    for n in ns:
        trials = 80 if n <= 8 else 40
        with_leaf = two_ks = valid_two = 0
        for _ in range(trials):
            path = random_geodesic(n, rng)
            if path is None:
                continue
            att = attachable_leaves(path)
            if att:
                with_leaf += 1
            if len(att) >= 2:
                two_ks += 1
            leaves = [(k, q) for k, qs in att.items() for q in qs]
            found = False
            for i in range(len(leaves)):
                for j in range(i + 1, len(leaves)):
                    k1, q1 = leaves[i]
                    k2, q2 = leaves[j]
                    if lcs(q1, q2) == n - (abs(k1 - k2) + 2):
                        found = True
            if found:
                valid_two += 1
        print(
            "n=%2d (%d random geodesics): with_leaf=%d, >=2_ks=%d, valid_2leaves=%d"
            % (n, trials, with_leaf, two_ks, valid_two)
        )
    print("Two-leaf geodesic experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
