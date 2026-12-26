#!/usr/bin/env python3
"""Try to grow a height-2 branch backwards from a candidate leaf.

The script starts from a hand-picked permutation with the LIS/LDS values
required at distance 2 from a geodesic vertex, then looks for a one-move
parent with the preceding LIS/LDS pair.

Usage (from the repository root):
    python verification/embeddings/exp5b_backwards_h2.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.core import single_moves
from verification.common import lcs, lds, lis


def test_from_q2(q2, n):
    print("Testing q2=%s (n=%d, LIS=%d, LDS=%d)" % (q2, n, lis(q2), lds(q2)))
    length, dec = lis(q2), lds(q2)
    q1s = [p for p in single_moves(q2) if lis(p) == length + 1 and lds(p) == dec + 1]
    print("  candidates for q1: %d" % len(q1s))
    pairs = []
    for q1 in q1s:
        for vk in single_moves(q1):
            if lis(vk) == length + 2 and lds(vk) == dec + 2 and lcs(vk, q2) == n - 2:
                pairs.append((q1, vk))
    print("  pairs (q1, v_k) with the required distances: %d" % len(pairs))
    return pairs


def main():
    test_from_q2((6, 1, 7, 2, 8, 3, 9, 4, 10, 5), 10)
    test_from_q2((8, 4, 1, 9, 5, 2, 10, 6, 3, 7), 10)
    test_from_q2((12, 7, 1, 8, 2, 9, 3, 10, 4, 11, 5, 6), 12)
    print("Backwards height-2 experiment complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
