#!/usr/bin/env python3
"""Exploratory shift construction for weight-2 codes.

For each pair u < v the script inserts u after slot (v+3) mod n and v after
slot (u+3) mod n, keeps the words of weight 2, and reports how large a
greedy subcode with LCS <= n-3 can be.  This construction is recorded for
comparison; it is not one of the paper's certified families.

Usage (from the repository root):
    python verification/codes/test_shift.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs, lis


def make_perm(n, u, v, su, sv):
    base = [x for x in range(1, n + 1) if x != u and x != v]
    items = [(x, 0, x) for x in base]
    if su == sv:
        hi, lo = max(u, v), min(u, v)
        items.append((su, 1, hi))
        items.append((su, 2, lo))
    else:
        items.append((su, 1, u))
        items.append((sv, 1, v))
    items.sort()
    return [x for _, _, x in items]


def main():
    for n in (10, 15, 20, 25):
        valid = []
        for u in range(1, n + 1):
            for v in range(u + 1, n + 1):
                perm = make_perm(n, u, v, (v + 3) % n, (u + 3) % n)
                if lis(perm) == n - 2:
                    valid.append(((u, v), perm))
        conflicts = 0
        deg = [0] * len(valid)
        for i in range(len(valid)):
            for j in range(i + 1, len(valid)):
                if lcs(valid[i][1], valid[j][1]) > n - 3:
                    conflicts += 1
                    deg[i] += 1
                    deg[j] += 1
        order = sorted(range(len(valid)), key=lambda i: deg[i])
        chosen = []
        for i in order:
            if all(lcs(valid[i][1], valid[j][1]) <= n - 3 for j in chosen):
                chosen.append(i)
        total = n * (n - 1) // 2
        print(
            "n=%2d: C(n,2)=%3d, valid_wt2=%3d, conflicts=%4d, code_size=%3d (ratio=%.4f)"
            % (n, total, len(valid), conflicts, len(chosen), len(chosen) / total)
        )
    print("Shift experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
