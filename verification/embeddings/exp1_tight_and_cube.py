#!/usr/bin/env python3
"""Hypercube embeddings and a census of diameter-tight trees.

A tree is diameter-tight when n*(T) = diam(T) + 1.  The closed form decides
n* for every tree, so the census no longer needs exponential search.  The
Erdős–Szekeres product test is recorded alongside the classification.

Usage (from the repository root):
    python verification/embeddings/exp1_tight_and_cube.py
    python verification/embeddings/exp1_tight_and_cube.py --m-max 12
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.trees import all_distances, free_trees
from verification.cubes import verify_hypercube
from verification.optimal import closed_form_nstar


def erdos_szekeres_ok(tree):
    dist = all_distances(tree)
    diam = max(max(d.values()) for d in dist.values())
    verts = list(tree)
    pairs = [(u, v) for i, u in enumerate(verts) for v in verts[i + 1 :] if dist[u][v] == diam]
    if len(pairs) != 1:
        return False, diam, "multi_diam"
    u, v = pairs[0]
    for w in verts:
        a = dist[u][w]
        b = dist[w][v]
        if (diam + 1 - a) * (diam + 1 - b) < diam + 1:
            return False, diam, "fails_ES"
    if diam == len(tree) - 1:
        return True, diam, "path"
    return True, diam, "passes_ES"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m-max", type=int, default=10)
    args = parser.parse_args()

    print("=== Verifying Q_{n-1} -> S_n ===")
    for n in range(2, 8):
        ok, nverts, msg = verify_hypercube(n)
        print("n=%d, Q_%d (%d verts): isometric = %s" % (n, n - 1, nverts, ok))
        if not ok:
            print("FAILED:", msg)
            return 1

    print("\n=== Diameter-tight census via the closed form ===")
    for m in range(2, args.m_max + 1):
        counts = {"path": 0, "multi_diam": 0, "fails_ES": 0, "tight": 0, "not_tight": 0}
        for tree in free_trees(m):
            ok_es, diam, reason = erdos_szekeres_ok(tree)
            counts[reason] = counts.get(reason, 0) + 1
            ns = closed_form_nstar(tree)
            if ns == diam + 1:
                counts["tight"] += 1
            else:
                counts["not_tight"] += 1
            del ok_es
        print("m=%2d (%3d trees): %s" % (m, len(free_trees(m)), counts))
    print("Tight-embedding census complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
