#!/usr/bin/env python3
"""Verify the constructive optimal embedding on every free tree up to m=12.

This is the same characterization checked by
``verification/trees/verify_characterization.py``, written as a second
driver so a reviewer can run the grand-theorem census on its own.

Usage (from the repository root):
    python verification/embeddings/verify_grand_theorem.py
    python verification/embeddings/verify_grand_theorem.py --quick
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.optimal import verify_all_free_trees, verify_base_certificates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="stop at m=10")
    args = parser.parse_args()
    m_max = 10 if args.quick else 12

    print("=== The 4 base embeddings (n*(H) = |V(H)| - 1) ===")
    for name, m, n in verify_base_certificates():
        print("  %s: m=%d embeds into S_%d" % (name, m, n))

    print("\n=== Constructive optimal embedding on all trees up to m=%d ===" % m_max)
    t0 = time.time()
    summaries, total = verify_all_free_trees(m_max=m_max)
    for row in summaries:
        print(
            "m=%2d (%3d trees): n*=m-1: %3d, n*=m: %2d"
            % (row["m"], row["trees"], row["nstar_eq_m1"], row["nstar_eq_m"])
        )
    print("TOTAL VERIFIED: %d trees in %.2fs" % (total, time.time() - t0))
    if not args.quick and total != 986:
        print("FAILED: expected 986 trees")
        return 1
    print("Grand theorem census passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
