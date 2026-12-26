#!/usr/bin/env python3
"""Check the universal upper bound n*(T) <= |V(T)| by the m-embedding.

Every tree on m vertices admits the canonical embedding into S_m constructed
by ``construct_m_embedding``.  The script checks every free tree through
m=9 and a few random larger trees.  With --search it also recomputes exact
n* by the library search for m <= 7.

Usage (from the repository root):
    python verification/trees/verify_dichotomy.py
    python verification/trees/verify_dichotomy.py --search
"""

import argparse
import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from ulam.embed import n_star, verify_embedding
from ulam.trees import diameter, free_trees, max_degree
from verification.optimal import closed_form_nstar, construct_m_embedding


def random_tree(m, rng):
    adj = {i: [] for i in range(m)}
    for i in range(1, m):
        parent = rng.randrange(i)
        adj[i].append(parent)
        adj[parent].append(i)
    return adj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", action="store_true", help="also run exact n* search for m<=7")
    args = parser.parse_args()

    for m in range(2, 10):
        trees = free_trees(m)
        for tree in trees:
            emb = construct_m_embedding(tree)
            if not verify_embedding(tree, emb):
                print("FAILED m-embedding at m=%d" % m)
                return 1
        print("m=%d: m-embedding verified on all %d trees" % (m, len(trees)))

    rng = random.Random(42)
    for m in (20, 30, 50):
        for _ in range(5):
            tree = random_tree(m, rng)
            if not verify_embedding(tree, construct_m_embedding(tree)):
                print("FAILED random m-embedding at m=%d" % m)
                return 1
        print("m=%d: m-embedding verified on 5 random trees" % m)

    if args.search:
        print("\n=== Exact n*(T) versus the closed form, m=2..7 ===")
        for m in range(2, 8):
            for tree in free_trees(m):
                exact = n_star(tree, start=m - 1, n_max=m)
                predicted = closed_form_nstar(tree)
                if exact != predicted:
                    print(
                        "FAILED m=%d diam=%d Delta=%d exact=%d predicted=%d"
                        % (m, diameter(tree), max_degree(tree), exact, predicted)
                    )
                    return 1
            print("m=%d: exact search agrees with the closed form" % m)
    print("Dichotomy checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
