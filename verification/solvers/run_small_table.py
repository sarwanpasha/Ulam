#!/usr/bin/env python3
"""Compile the C clique solvers and check a table of exact small-n values.

The third command-line parameter of each solver is the LCS-gap d: two
codewords must satisfy LCS <= n - d, equivalently Ulam distance at least 2d.

Usage (from the repository root):
    python verification/solvers/run_small_table.py
    python verification/solvers/run_small_table.py --full
    verification/solvers/ulam_clique 6 2 3 1
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from verification.csolver import verify_small_tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also compute A_U(7,2,3)")
    args = parser.parse_args()
    reports = verify_small_tables(include_n7=args.full)
    for kind, n, ell, d, value, line in reports:
        print("%s  %s" % (kind, line))
        del n, ell, d, value
    print("Small-n A_U table passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
