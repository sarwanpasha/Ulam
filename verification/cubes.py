"""Isometric embeddings of hypercubes and even cycles into (S_n, d_U).

The valley embedding sends a bit vector ``b`` in {0,1}^{n-1} to a permutation
of [n] by starting from [1] and inserting symbol j at the front when b_{j-1}
is 1 and at the back when b_{j-1} is 0.  The image is an isometric copy of
the Hamming cube Q_{n-1} inside S_n, with Hamming distance equal to the
LCS-gap n - LCS (half the Ulam distance).
"""

from itertools import product

from verification.common import lcs, ulam_distance


def valley_permutation(bits):
    """Permutation of [n] associated with a bit vector of length n-1."""
    perm = [1]
    for j, bit in enumerate(bits, start=2):
        if bit == 0:
            perm.append(j)
        else:
            perm.insert(0, j)
    return tuple(perm)


def valley_embedding(n):
    """Dict mapping each vertex of Q_{n-1} to its valley permutation in S_n."""
    if n < 1:
        raise ValueError("n must be at least 1")
    return {bits: valley_permutation(bits) for bits in product([0, 1], repeat=n - 1)}


def verify_hypercube(n):
    """Check that the valley embedding of Q_{n-1} into S_n is isometric.

    Returns (ok, n_vertices, message).
    """
    phi = valley_embedding(n)
    verts = list(phi)
    for i, u in enumerate(verts):
        for v in verts[i + 1 :]:
            hamming = sum(a != b for a, b in zip(u, v))
            if n - lcs(phi[u], phi[v]) != hamming:
                return False, len(verts), "LCS-gap mismatch on %s, %s" % (u, v)
            if ulam_distance(phi[u], phi[v]) != 2 * hamming:
                return False, len(verts), "Ulam mismatch on %s, %s" % (u, v)
    return True, len(verts), "ok"


def even_cycle_vertices(r):
    """A 2r-cycle in Q_r, listed as bit vectors of length r."""
    verts = []
    for i in range(r + 1):
        verts.append((1,) * i + (0,) * (r - i))
    for i in range(1, r):
        verts.append((0,) * i + (1,) * (r - i))
    return verts


def verify_even_cycle(r):
    """Check that C_{2r} embeds isometrically into S_{r+1} via valley words."""
    verts = even_cycle_vertices(r)
    phi = [valley_permutation(bits) for bits in verts]
    n = r + 1
    order = 2 * r
    for i in range(order):
        for j in range(i + 1, order):
            d_cyc = min(j - i, order - (j - i))
            if n - lcs(phi[i], phi[j]) != d_cyc:
                return False, "cycle distance mismatch at %d, %d" % (i, j)
            if ulam_distance(phi[i], phi[j]) != 2 * d_cyc:
                return False, "Ulam cycle mismatch at %d, %d" % (i, j)
    return True, "ok"
