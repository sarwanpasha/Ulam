#!/usr/bin/env python3
"""Master runner for every computational claim checked by this repository.

Default mode verifies:
* the four base-case embedding certificates;
* the constructive optimal embedding of all 986 free trees with at most
  12 vertices;
* the explicit F_p product, lower-half, and quadratic codes;
* exact small-n values of A_U(n, ell, d) from the C clique solvers;
* isometric embeddings of Q_{n-1} and even cycles.

Usage (from the repository root):
    python verification/run_all.py
    python verification/run_all.py --quick
    python verification/run_all.py --full
"""

import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def run_script(relpath, extra=None):
    cmd = [sys.executable, os.path.join(ROOT, relpath)]
    if extra:
        cmd.extend(extra)
    print("\n----- %s -----" % " ".join([relpath] + (extra or [])))
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=ROOT)
    elapsed = time.time() - t0
    if proc.returncode != 0:
        print("FAILED %s (exit %d, %.2fs)" % (relpath, proc.returncode, elapsed))
        return False
    print("ok %s (%.2fs)" % (relpath, elapsed))
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="smaller census, skip n=7 clique")
    parser.add_argument("--full", action="store_true", help="include n=7 clique and larger F_p sweeps")
    args = parser.parse_args()

    jobs = []
    tree_flag = ["--quick"] if args.quick else []
    code_flag = ["--full"] if args.full else []
    solver_flag = ["--full"] if args.full else []

    jobs.append(("verification/trees/verify_characterization.py", tree_flag))
    jobs.append(("verification/embeddings/verify_grand_theorem.py", tree_flag))
    jobs.append(("verification/trees/verify_ds_and_tables.py", ["--full"] if args.full else []))
    jobs.append(("verification/trees/verify_dichotomy.py", []))
    jobs.append(("verification/trees/test_Hk.py", []))
    jobs.append(("verification/codes/verify_alg.py", code_flag))
    jobs.append(("verification/codes/verify_lower_half.py", code_flag))
    jobs.append(("verification/codes/verify_quad.py", []))
    jobs.append(("verification/codes/verify_scale.py", code_flag))
    jobs.append(("verification/codes/analyze.py", []))
    jobs.append(("verification/embeddings/verify_partial_cubes.py", ["--full"] if args.full else []))
    jobs.append(("verification/embeddings/exp1_tight_and_cube.py", []))
    jobs.append(("verification/solvers/run_small_table.py", solver_flag))

    if args.full:
        jobs.extend(
            [
                ("verification/codes/test_transp.py", []),
                ("verification/codes/test_shift.py", []),
                ("verification/codes/test_sumslot.py", []),
                ("verification/codes/test_general.py", []),
                ("verification/trees/fast_dichotomy.py", []),
                ("verification/trees/classify_all.py", []),
                ("verification/embeddings/exp2_tight_structure.py", []),
                ("verification/embeddings/exp3_two_leaves.py", []),
                ("verification/embeddings/exp3b_leaf_diffs.py", []),
                ("verification/embeddings/exp4_pivots.py", []),
                ("verification/embeddings/exp5_branch_height2.py", []),
                ("verification/embeddings/exp5b_backwards_h2.py", []),
                ("verification/embeddings/exp6_min_nstar_vs_m.py", ["--m-max", "12"]),
                ("verification/embeddings/exp7_dichotomy.py", ["--m-max", "12"]),
            ]
        )

    print("Ulam companion verification")
    print("mode:", "quick" if args.quick else ("full" if args.full else "default"))
    failed = []
    t0 = time.time()
    for relpath, extra in jobs:
        if not run_script(relpath, extra):
            failed.append(relpath)
    print("\n==== summary ====")
    print("checks: %d, failed: %d, time: %.2fs" % (len(jobs), len(failed), time.time() - t0))
    if failed:
        for name in failed:
            print("  FAILED", name)
        return 1
    print("All computational claims verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
