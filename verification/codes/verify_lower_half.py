#!/usr/bin/env python3
"""Verify sampled lower-half F_p codes.

Blocks are drawn from {1, ..., floor(p/2)} and the slot of x is the product
of (x-y) over the rest of the block, multiplied by (x-r) for a multiset of
roots in the upper half of F_p.  The degree of the extra factor is
m = ell - d + 1.

Usage (from the repository root):
    python verification/codes/verify_lower_half.py
    python verification/codes/verify_lower_half.py --full
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.fp_codes import verify_lower_half


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="use the larger prime 151 cases")
    args = parser.parse_args()

    cases = [(101, 2, 2), (101, 3, 3), (101, 3, 2)]
    if args.full:
        cases.extend([(151, 4, 3), (151, 4, 2)])

    ok = True
    for p, ell, d in cases:
        result = verify_lower_half(p, ell, d)
        print(
            "p=%(p)d, ell=%(ell)d, d=%(d)d (m=%(m)d): |code|=%(size)d "
            "(checked %(pairs)d pairs) | bad_wt=%(bad_wt)d bad_dist=%(bad_dist)d" % result
        )
        if not result["ok"]:
            ok = False
    if not ok:
        print("FAILED")
        return 1
    print("All lower-half checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
