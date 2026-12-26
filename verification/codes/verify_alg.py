#!/usr/bin/env python3
"""Verify the F_p product-slot constant-weight codes.

Each surviving ell-block B produces a permutation of [p] by inserting the
values of B at slots given by products over F_p.  The script checks that
every retained word has weight ell and that pairwise LCS is at most
p - (ell + 1).

Usage (from the repository root):
    python verification/codes/verify_alg.py
    python verification/codes/verify_alg.py --full
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.fp_codes import verify_algebraic


def report(result):
    print(
        "p=%(p)2d ell=%(ell)d (c1=%(c1)d, c2=%(c2)d): |C|=%(size)5d / C(p,ell)=%(universe)6d"
        " | bad_wt=%(bad_wt)d bad_dist=%(bad_dist)d [%(checked)s]" % result
    )
    if result["sample_bad"]:
        print("  sample bad pair:", result["sample_bad"])
    return result["ok"] and (result["size"] > 0 or result["ell"] >= 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="include the larger primes")
    args = parser.parse_args()

    ok = True
    print("=== product-slot codes, default spacing c1=4*ell, c2=6*ell ===")
    cases = [(23, 2), (37, 2)]
    if args.full:
        cases.append((53, 2))
    for p, ell in cases:
        ok = report(verify_algebraic(p, ell)) and ok

    print("\n=== tighter constants c1=2*ell+1, c2=3*ell+1, ell=2 ===")
    for p in ([23, 37] if not args.full else [23, 37, 53]):
        ok = report(verify_algebraic(p, 2, c1=5, c2=7)) and ok

    print("\n=== ell=3 and ell=4 at small primes (the spacing filter may be empty) ===")
    for p, ell, c1, c2 in [(37, 3, 12, 18), (53, 3, 7, 10), (53, 4, 9, 13)]:
        result = verify_algebraic(p, ell, c1=c1, c2=c2)
        report(result)
        if not result["ok"]:
            ok = False
        if result["size"] == 0:
            print("  note: no block passed the spacing filter at this prime")

    if not ok:
        print("FAILED")
        return 1
    print("\nAll algebraic checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
