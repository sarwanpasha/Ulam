#!/usr/bin/env python3
"""Verify sampled root-free quadratic slot maps for ell=3, d=2.

The extra factor is a monic quadratic over F_p with no root in F_p, written
(x + c)^2 - nr where nr is a quadratic non-residue.

Usage (from the repository root):
    python verification/codes/verify_quad.py
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.fp_codes import verify_quadratic


def main():
    result = verify_quadratic()
    print(
        "Root-free quadratic test (p=%(p)d, ell=%(ell)d, d=%(d)d): "
        "|code|=%(size)d, pairs=%(pairs)d, bad_wt=%(bad_wt)d, bad_dist=%(bad_dist)d" % result
    )
    if not result["ok"]:
        print("FAILED")
        return 1
    print("Quadratic check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
