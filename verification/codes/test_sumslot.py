#!/usr/bin/env python3
"""Exploratory sum-slot constructions for constant-weight codes.

Test 1 places a reversed pair {u,v} at cut (u+v) mod n.  Test 2 builds a
greedy Steiner-like packing of triples and places each reversed triple at
cut sum(B) mod n.  Both experiments are recorded for comparison with the
F_p constructions.

Usage (from the repository root):
    python verification/codes/test_sumslot.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs, lis


def pi_block(n, block, cut):
    block_set = set(block)
    left = [x for x in range(1, cut + 1) if x not in block_set]
    mid = sorted(block, reverse=True)
    right = [x for x in range(cut + 1, n + 1) if x not in block_set]
    return left + mid + right


def greedy_code(words, max_lcs):
    conflicts = 0
    deg = [0] * len(words)
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if lcs(words[i], words[j]) > max_lcs:
                conflicts += 1
                deg[i] += 1
                deg[j] += 1
    order = sorted(range(len(words)), key=lambda i: deg[i])
    chosen = []
    for i in order:
        if all(lcs(words[i], words[j]) <= max_lcs for j in chosen):
            chosen.append(i)
    return conflicts, chosen


def main():
    print("=== TEST 1: ell=2, d=3, cut S(B) = (u+v) % n ===")
    for n in (10, 15, 20, 30):
        valid = []
        for u in range(1, n + 1):
            for v in range(u + 1, n + 1):
                perm = pi_block(n, (u, v), (u + v) % n)
                if lis(perm) == n - 2:
                    valid.append(perm)
        conflicts, chosen = greedy_code(valid, n - 3)
        total = n * (n - 1) // 2
        print(
            "n=%2d: C(n,2)=%3d, valid=%3d, conflicts=%3d, code=%3d (%.4f)"
            % (n, total, len(valid), conflicts, len(chosen), len(chosen) / total)
        )

    print("\n=== TEST 2: ell=3, d=5, greedy packing with cut sum(B) % n ===")
    for n in (13, 19, 25):
        used = set()
        blocks = []
        for a in range(1, n + 1):
            for b in range(a + 1, n + 1):
                if (a, b) in used:
                    continue
                for c in range(b + 1, n + 1):
                    if (a, c) in used or (b, c) in used:
                        continue
                    perm = pi_block(n, (a, b, c), (a + b + c) % n)
                    if lis(perm) == n - 3:
                        blocks.append(perm)
                        used.update({(a, b), (a, c), (b, c)})
                        break
        conflicts, chosen = greedy_code(blocks, n - 5)
        upper = (n * (n - 1)) // 6
        print(
            "n=%2d: STS_UB=%3d, packing=%3d, conflicts=%3d, code=%3d (%.4f)"
            % (n, upper, len(blocks), conflicts, len(chosen), len(chosen) / upper)
        )
    print("Sum-slot experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
