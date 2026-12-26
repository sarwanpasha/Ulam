#!/usr/bin/env python3
"""Record why unrestricted transpositions fail as a weight-2 code.

A transposition of two values at distance at least 2 has weight 2, but many
pairs of such words have LCS larger than n-3.  The script classifies the
failures for n=10.

Usage (from the repository root):
    python verification/codes/test_transp.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.common import lcs, lis


def transposition(n, u, v):
    perm = list(range(1, n + 1))
    perm[u - 1], perm[v - 1] = perm[v - 1], perm[u - 1]
    return perm


def main():
    n = 10
    pairs = [(u, v) for u in range(1, n + 1) for v in range(u + 2, n + 1)]
    bad_disjoint = []
    bad_shared = []
    for i in range(len(pairs)):
        for j in range(i + 1, len(pairs)):
            c = lcs(transposition(n, *pairs[i]), transposition(n, *pairs[j]))
            if c > n - 3:
                if set(pairs[i]) & set(pairs[j]):
                    bad_shared.append((pairs[i], pairs[j], c))
                else:
                    bad_disjoint.append((pairs[i], pairs[j], c))
    print("n=%d: total transpositions with v-u>=2: %d" % (n, len(pairs)))
    print("  bad_disjoint count: %d (sample: %s)" % (len(bad_disjoint), bad_disjoint[:5]))
    print("  bad_shared count: %d (sample: %s)" % (len(bad_shared), bad_shared[:10]))
    print("  every listed word has weight 2:", all(lis(transposition(n, u, v)) == n - 2 for u, v in pairs))
    print("Exploratory transposition census complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
