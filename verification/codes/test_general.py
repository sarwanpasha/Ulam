#!/usr/bin/env python3
"""Exploratory slot rules for weight-3 codes.

Test A inserts every triple at slots (sum(B) - x + 3) mod n.  Test B builds
a greedy packing of triples and assigns each element spaced slots.  These
are research experiments, not certified constructions.

Usage (from the repository root):
    python verification/codes/test_general.py
"""

import os
import random
import sys
from itertools import combinations

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs, lis, make_perm_slots


def greedy_indices(words, max_lcs):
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
    print("=== TEST A: ell=3, d=4, slots s_B(x) = (sum(B) - x + 3) % n ===")
    for n in (8, 10, 12, 14):
        valid = []
        for block in combinations(range(1, n + 1), 3):
            total = sum(block)
            slots = {x: (total - x + 3) % n for x in block}
            perm = make_perm_slots(n, block, slots)
            if lis(perm) == n - 3:
                valid.append(perm)
        conflicts, chosen = greedy_indices(valid, n - 4)
        universe = n * (n - 1) * (n - 2) // 6
        print(
            "n=%2d: C(n,3)=%3d, valid=%3d, conflicts=%4d, code=%3d (%.4f)"
            % (n, universe, len(valid), conflicts, len(chosen), len(chosen) / universe)
        )

    print("\n=== TEST B: ell=3, d=5, Steiner-like packing with spaced slots ===")
    rng = random.Random(42)
    for n in (13, 19, 25, 31):
        used = set()
        blocks = []
        for a in range(1, n + 1):
            for b in range(a + 1, n + 1):
                if (a, b) in used:
                    continue
                for c in range(b + 1, n + 1):
                    if (a, c) in used or (b, c) in used:
                        continue
                    blocks.append((a, b, c))
                    used.update({(a, b), (a, c), (b, c)})
                    break
        incident = {x: [] for x in range(1, n + 1)}
        for idx, block in enumerate(blocks):
            for x in block:
                incident[x].append(idx)
        block_slots = [{} for _ in blocks]
        for x in range(1, n + 1):
            cand = [s for s in range(0, n + 1, 2) if abs(s - x) >= 2]
            if len(cand) < len(incident[x]):
                cand = [s for s in range(0, n + 1) if abs(s - x) >= 2]
            rng.shuffle(cand)
            for k, bidx in enumerate(incident[x]):
                block_slots[bidx][x] = cand[k % len(cand)]
        valid = []
        for idx, block in enumerate(blocks):
            perm = make_perm_slots(n, block, block_slots[idx])
            if lis(perm) == n - 3:
                valid.append(perm)
        conflicts, chosen = greedy_indices(valid, n - 5)
        upper = n * (n - 1) // 6
        print(
            "n=%2d: STS_UB=%3d, pack=%3d, valid=%3d, conflicts=%3d, code=%3d (%.4f)"
            % (n, upper, len(blocks), len(valid), conflicts, len(chosen), len(chosen) / upper)
        )
    print("General slot experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
