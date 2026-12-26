"""Explicit F_p slot-insertion codes for constant-weight Ulam codes.

A block B of size ell is turned into a permutation of [p] by leaving the
complement of B in increasing order and inserting each x in B at a slot
determined by a polynomial over F_p.  Two spacing conditions, written
(P1') and (P2) in the research notes, force the resulting words to have
weight ell and pairwise LCS at most p - (ell + 1) when the construction
succeeds.
"""

from itertools import combinations
from math import comb
import random

from verification.common import check_constant_weight_code, lis, lcs, make_perm_slots


def product_slots(block, p):
    """Slot of x in B is the product of (x - y) over y in B, y != x, in F_p."""
    slots = {}
    for x in block:
        prod = 1
        for y in block:
            if y != x:
                prod = (prod * (x - y)) % p
        slots[x] = prod
    return slots


def spacing_ok(block, slots, c1, c2):
    """Check (P1') |s(x) - y| >= c1 and (P2) |s(x) - s(y)| >= c2."""
    for x in block:
        sx = slots[x]
        for y in block:
            if abs(sx - y) < c1:
                return False
    items = list(block)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if abs(slots[items[i]] - slots[items[j]]) < c2:
                return False
    return True


def algebraic_code(p, ell, c1=None, c2=None):
    """All product-slot codewords over F_p that pass the spacing filter."""
    if c1 is None:
        c1 = 4 * ell
    if c2 is None:
        c2 = 6 * ell
    code = []
    for block in combinations(range(1, p + 1), ell):
        slots = product_slots(block, p)
        if not spacing_ok(block, slots, c1, c2):
            continue
        perm = make_perm_slots(p, block, slots)
        code.append((block, slots, perm))
    return code


def verify_algebraic(p, ell, c1=None, c2=None, pair_limit=800):
    """Build the product-slot code and check weights and pairwise distances.

    If the code has at most ``pair_limit`` words every pair is checked;
    otherwise 50,000 seeded random pairs are checked.  Returns a result dict.
    """
    if c1 is None:
        c1 = 4 * ell
    if c2 is None:
        c2 = 6 * ell
    code = algebraic_code(p, ell, c1=c1, c2=c2)
    words = [perm for _, _, perm in code]
    bad_wt = sum(1 for w in words if lis(w) != p - ell)
    bad_dist = 0
    sample_bad = None
    if len(code) <= pair_limit:
        checked = "all %d pairs" % (len(code) * (len(code) - 1) // 2)
        for i in range(len(code)):
            for j in range(i + 1, len(code)):
                gap = lcs(code[i][2], code[j][2])
                if gap > p - (ell + 1):
                    bad_dist += 1
                    if sample_bad is None:
                        sample_bad = (code[i][0], code[j][0], gap)
    else:
        rng = random.Random(0)
        checked = "50000 random pairs"
        for _ in range(50000):
            i, j = rng.sample(range(len(code)), 2)
            gap = lcs(code[i][2], code[j][2])
            if gap > p - (ell + 1):
                bad_dist += 1
                if sample_bad is None:
                    sample_bad = (code[i][0], code[j][0], gap)
    return {
        "p": p,
        "ell": ell,
        "c1": c1,
        "c2": c2,
        "size": len(code),
        "universe": comb(p, ell),
        "bad_wt": bad_wt,
        "bad_dist": bad_dist,
        "checked": checked,
        "sample_bad": sample_bad,
        "ok": bad_wt == 0 and bad_dist == 0,
    }


def lower_half_slots(block, roots, p):
    """Product slots multiplied by (x - r) for each root r."""
    slots = {}
    for x in block:
        val = 1
        for y in block:
            if y != x:
                val = (val * (x - y)) % p
        for r in roots:
            val = (val * (x - r)) % p
        slots[x] = val
    return slots


def verify_lower_half(p, ell, d, n_target=200, seed=42):
    """Sample lower-half F_p codes with blocks in {1, ..., floor(p/2)}."""
    m = ell - d + 1
    upper = list(range(1, p // 2 + 1))
    roots_pool = list(range(p // 2 + 1, p + 1))
    c1, c2 = 4 * ell, 6 * ell
    rng = random.Random(seed)
    seen = set()
    code = []

    def consider(block, roots):
        key = (block, roots)
        if key in seen:
            return
        slots = lower_half_slots(block, roots, p)
        if spacing_ok(block, slots, c1, c2):
            seen.add(key)
            code.append((block, roots, make_perm_slots(p, block, slots)))

    for _ in range(30000):
        if len(code) >= n_target:
            break
        block = tuple(sorted(rng.sample(upper, ell)))
        roots = tuple(sorted(rng.choices(roots_pool, k=m)))
        consider(block, roots)

    if code:
        block0 = code[0][0]
        for _ in range(2000):
            if len(code) >= n_target + 100:
                break
            roots = tuple(sorted(rng.choices(roots_pool, k=m)))
            consider(block0, roots)

    words = [perm for _, _, perm in code]
    bad_wt, bad_dist = check_constant_weight_code(words, p, ell, d)
    return {
        "p": p,
        "ell": ell,
        "d": d,
        "m": m,
        "size": len(code),
        "pairs": len(code) * (len(code) - 1) // 2,
        "bad_wt": bad_wt,
        "bad_dist": bad_dist,
        "ok": len(code) > 0 and bad_wt == 0 and bad_dist == 0,
    }


def quadratic_nonresidues(p):
    squares = {(x * x) % p for x in range(1, p)}
    return [x for x in range(1, p) if x not in squares]


def verify_quadratic(p=101, ell=3, d=2, n_target=250, seed=7):
    """Sample root-free monic quadratic slot maps for ell=3, d=2."""
    c1, c2 = 4 * ell, 6 * ell
    qnr = quadratic_nonresidues(p)
    rng = random.Random(seed)
    seen = set()
    code = []

    def consider(block, c, nr):
        key = (block, c, nr)
        if key in seen:
            return
        slots = {}
        for x in block:
            val = ((x + c) * (x + c) - nr) % p
            for y in block:
                if y != x:
                    val = (val * (x - y)) % p
            slots[x] = val
        if spacing_ok(block, slots, c1, c2):
            seen.add(key)
            # Quadratic notes insert with ordinary order on ties.
            code.append(make_perm_slots(p, block, slots, decreasing_ties=False))

    for _ in range(40000):
        if len(code) >= n_target:
            break
        block = tuple(sorted(rng.sample(range(1, p + 1), ell)))
        consider(block, rng.randrange(p), rng.choice(qnr))

    bad_wt, bad_dist = check_constant_weight_code(code, p, ell, d)
    return {
        "p": p,
        "ell": ell,
        "d": d,
        "size": len(code),
        "pairs": len(code) * (len(code) - 1) // 2,
        "bad_wt": bad_wt,
        "bad_dist": bad_dist,
        "ok": len(code) > 0 and bad_wt == 0 and bad_dist == 0,
    }


def survival_fraction(p, ell, trials=10000, seed=123):
    """Fraction of random ell-blocks whose product slots pass (P1') and (P2)."""
    c1, c2 = 4 * ell, 6 * ell
    rng = random.Random(seed)
    ok_cnt = 0
    sample = []
    seen = set()
    for _ in range(trials):
        block = tuple(sorted(rng.sample(range(1, p + 1), ell)))
        slots = product_slots(block, p)
        if spacing_ok(block, slots, c1, c2):
            ok_cnt += 1
            if block not in seen and len(sample) < 150:
                seen.add(block)
                sample.append(make_perm_slots(p, block, slots))
    bad_wt, bad_dist = (0, 0)
    if sample:
        bad_wt, bad_dist = check_constant_weight_code(sample, p, ell, ell + 1)
    return {
        "p": p,
        "ell": ell,
        "survival": ok_cnt / float(trials),
        "sample": len(sample),
        "bad_wt": bad_wt,
        "bad_dist": bad_dist,
        "ok": bad_wt == 0 and bad_dist == 0,
    }
