"""Compile and run the exact C clique solvers for small n."""

import os
import re
import shutil
import subprocess

SOLVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solvers")

# Known exact values used as regression checks.  The third parameter is the
# LCS-gap d, so the minimum Ulam distance is 2d.
EXACT_CASES = [
    # n, ell, d, expected A_U, print_code
    (4, 1, 2, 4, False),
    (5, 2, 3, 4, False),
    (6, 1, 2, 6, False),
    (6, 2, 3, 11, True),
    (6, 2, 4, 3, False),
    (6, 3, 4, 4, False),
]

BOUNDED_CASES = [
    (5, 2, 2, 18, False),
    (5, 2, 3, 4, False),
    (6, 2, 3, 11, False),
]


def compiler():
    for name in ("gcc", "clang", "cc"):
        path = shutil.which(name)
        if path:
            return path
    return None


def build_solvers(root=None):
    """Compile both solvers.  Returns (exact_path, bounded_path) or raises."""
    cc = compiler()
    if cc is None:
        raise RuntimeError("no C compiler found (need gcc, clang, or cc)")
    exact = os.path.join(SOLVER_DIR, "ulam_clique")
    bounded = os.path.join(SOLVER_DIR, "ulam_clique_bounded")
    subprocess.check_call(
        [cc, "-O2", "-std=c11", "-Wall", "-o", exact, os.path.join(SOLVER_DIR, "ulam_clique.c")]
    )
    subprocess.check_call(
        [
            cc,
            "-O2",
            "-std=c11",
            "-Wall",
            "-o",
            bounded,
            os.path.join(SOLVER_DIR, "ulam_clique_bounded.c"),
        ]
    )
    return exact, bounded


def parse_au(line):
    match = re.search(r"A_U=(\d+)(\+)?", line)
    if not match:
        raise ValueError("could not parse solver output: %s" % line)
    return int(match.group(1)), bool(match.group(2))


def run_solver(binary, n, ell, d, print_code=False, node_limit=None):
    cmd = [binary, str(n), str(ell), str(d), "1" if print_code else "0"]
    if node_limit is not None:
        cmd.append(str(node_limit))
    proc = subprocess.run(cmd, check=False, capture_output=True, text=True)
    if proc.returncode not in (0, 2):
        raise RuntimeError("solver failed: %s\n%s" % (proc.stdout, proc.stderr))
    first = proc.stdout.strip().splitlines()[0]
    value, incomplete = parse_au(first)
    return {
        "line": first,
        "A_U": value,
        "incomplete": incomplete,
        "stdout": proc.stdout,
        "returncode": proc.returncode,
    }


def verify_small_tables(include_n7=False):
    """Build the solvers and check the recorded small-n values."""
    exact, bounded = build_solvers()
    reports = []
    for n, ell, d, expected, show in EXACT_CASES:
        result = run_solver(exact, n, ell, d, print_code=show)
        if result["incomplete"] or result["A_U"] != expected:
            raise AssertionError(
                "exact A_U(%d,%d,%d) = %s, expected %d" % (n, ell, d, result["line"], expected)
            )
        reports.append(("exact", n, ell, d, result["A_U"], result["line"]))
    for n, ell, d, expected, show in BOUNDED_CASES:
        result = run_solver(bounded, n, ell, d, print_code=show)
        if result["incomplete"] or result["A_U"] != expected:
            raise AssertionError(
                "bounded A_U(%d,%d,%d) = %s, expected %d"
                % (n, ell, d, result["line"], expected)
            )
        reports.append(("bounded", n, ell, d, result["A_U"], result["line"]))
    if include_n7:
        result = run_solver(exact, 7, 2, 3, print_code=False)
        if result["incomplete"] or result["A_U"] != 17:
            raise AssertionError("exact A_U(7,3,2) = %s, expected 17" % result["line"])
        reports.append(("exact", 7, 2, 3, result["A_U"], result["line"]))
    return reports
