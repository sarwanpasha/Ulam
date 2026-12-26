#!/usr/bin/env python3
"""Measure how often product slots survive the spacing filter as p grows.

For each ell in {2,3,4} the script samples 10,000 random blocks and reports
the survival fraction of (P1') and (P2) with c1=4*ell and c2=6*ell.  At
p=101 it also checks a deduplicated sample of surviving words for weight
and pairwise distance.

Usage (from the repository root):
    python verification/codes/verify_scale.py
    python verification/codes/verify_scale.py --full
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.fp_codes import survival_fraction


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="include p=503 and p=1009")
    args = parser.parse_args()
    primes = [67, 101, 211]
    if args.full:
        primes.extend([503, 1009])

    ok = True
    for ell in (2, 3, 4):
        print("=== ell=%d (c1=%d, c2=%d) ===" % (ell, 4 * ell, 6 * ell))
        for p in primes:
            result = survival_fraction(p, ell)
            print("  p=%4d: survival = %.4f" % (p, result["survival"]))
            if p == 101:
                print(
                    "    sample %d distinct surviving blocks: bad_wt=%d, bad_dist=%d"
                    % (result["sample"], result["bad_wt"], result["bad_dist"])
                )
                if not result["ok"]:
                    ok = False
    if not ok:
        print("FAILED")
        return 1
    print("Scale checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
