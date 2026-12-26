"""Shared permutation utilities for the verification scripts.

Distances use the paper's scale-two Ulam metric
``d_U(s, t) = 2 (n - LCS(s, t))``.  Several research scripts also speak of
the LCS-gap ``n - LCS``, which is half the Ulam distance.
"""

from bisect import bisect_left


def lis(seq):
    """Length of a longest strictly increasing subsequence."""
    tails = []
    for x in seq:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def lcs(a, b):
    """Length of a longest common subsequence of two permutations of [n]."""
    pos = {v: i for i, v in enumerate(b)}
    return lis([pos[v] for v in a])


def ulam_distance(a, b):
    """Ulam distance ``2 * (n - LCS(a, b))``."""
    return 2 * (len(a) - lcs(a, b))


def lds(seq):
    """Length of a longest strictly decreasing subsequence."""
    return lis(tuple(reversed(seq)))


def make_perm_slots(n, block, slots, decreasing_ties=True):
    """Insert each value ``x`` of ``block`` after the slot ``slots[x]``.

    Values outside ``block`` stay in increasing order.  Slot 0 means "in front
    of 1".  When two inserted values share a slot they are written in
    decreasing order if ``decreasing_ties`` is true, which is the convention
    used by the F_p constructions.
    """
    block_set = set(block)
    items = [(x, 0, x) for x in range(1, n + 1) if x not in block_set]
    for x in block:
        tie = -x if decreasing_ties else x
        items.append((slots[x], 1, tie))
    items.sort()
    out = []
    for _, tag, payload in items:
        out.append(-payload if tag == 1 and decreasing_ties else payload)
    return out


def check_constant_weight_code(words, n, ell, min_gap):
    """Return (bad_weight, bad_distance) counts for a candidate code.

    Every word must have LIS ``n - ell``.  Every pair must have LCS at most
    ``n - min_gap``, equivalently Ulam distance at least ``2 * min_gap``.
    """
    bad_wt = 0
    for w in words:
        if lis(w) != n - ell:
            bad_wt += 1
    bad_dist = 0
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if lcs(words[i], words[j]) > n - min_gap:
                bad_dist += 1
    return bad_wt, bad_dist
