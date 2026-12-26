"""Closed-form symbol cost and an O(m^2) optimal embedding of any finite tree.

For a tree T on m vertices the symbol cost n*(T) is the least n such that T
embeds isometrically, with all distances doubled, into (S_n, d_U).  The
characterization checked here is:

* n*(T) = m if T is a path, a spider S(1, 1, c), or the spider S(1, 2, 2);
* n*(T) = m - 1 otherwise.

The four minimal trees with n* = m - 1 are K_{1,4}, the double spider H_1 =
DS(2,2), and the spiders S(1,2,3) and S(2,2,2).  Every other tree with
n* = m - 1 contains one of these four as a topological minor and is obtained
from that minor by leaf grafting and edge subdivision.
"""

from ulam.embed import verify_embedding
from ulam.trees import all_distances, free_trees, make_tree


# ---------------------------------------------------------------------------
# Base certificates.  Each embedding was found by search and is re-checked
# from the definition when the certificates are loaded.
# ---------------------------------------------------------------------------

BASE_K14_TREE = make_tree([(0, 1), (0, 2), (0, 3), (0, 4)])
BASE_K14_EMB = {
    0: (1, 2, 3, 4),
    1: (2, 3, 4, 1),
    2: (1, 3, 4, 2),
    3: (3, 1, 2, 4),
    4: (4, 1, 2, 3),
}

BASE_H1_TREE = make_tree([(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)])
BASE_H1_EMB = {
    0: (1, 2, 3, 4, 5),
    1: (2, 3, 1, 4, 5),
    2: (1, 3, 4, 5, 2),
    3: (1, 2, 4, 5, 3),
    4: (4, 2, 3, 1, 5),
    5: (5, 2, 3, 1, 4),
}

BASE_S123_TREE = make_tree([(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (5, 6)])
BASE_S123_EMB = {
    0: (1, 2, 3, 4, 5, 6),
    1: (1, 2, 4, 5, 6, 3),
    2: (2, 3, 1, 4, 5, 6),
    3: (2, 5, 3, 1, 4, 6),
    4: (1, 3, 4, 5, 2, 6),
    5: (4, 1, 3, 5, 2, 6),
    6: (6, 4, 1, 3, 5, 2),
}

BASE_S222_TREE = make_tree([(0, 1), (1, 2), (0, 3), (3, 4), (0, 5), (5, 6)])
BASE_S222_EMB = {
    0: (1, 2, 3, 4, 5, 6),
    1: (2, 3, 1, 4, 5, 6),
    2: (2, 3, 1, 5, 6, 4),
    3: (1, 3, 4, 2, 5, 6),
    4: (5, 1, 3, 4, 2, 6),
    5: (1, 2, 4, 5, 3, 6),
    6: (6, 1, 2, 4, 5, 3),
}


def base_certificates():
    """Return the four named base trees together with embeddings into S_{m-1}."""
    return [
        ("K_{1,4}", BASE_K14_TREE, BASE_K14_EMB, 4),
        ("H_1", BASE_H1_TREE, BASE_H1_EMB, 5),
        ("S(1,2,3)", BASE_S123_TREE, BASE_S123_EMB, 6),
        ("S(2,2,2)", BASE_S222_TREE, BASE_S222_EMB, 6),
    ]


def verify_base_certificates():
    """Recompute every pairwise distance of the four base embeddings."""
    results = []
    for name, tree, emb, n in base_certificates():
        if len(next(iter(emb.values()))) != n:
            raise AssertionError("%s uses the wrong number of symbols" % name)
        if set(emb) != set(tree):
            raise AssertionError("%s does not label every vertex" % name)
        if not verify_embedding(tree, emb):
            raise AssertionError("%s embedding failed the distance check" % name)
        results.append((name, len(tree), n))
    return results


def spider_leg_lengths(tree):
    """If T has a unique degree-3 vertex, return the three sorted leg lengths."""
    deg3 = [v for v in tree if len(tree[v]) == 3]
    if len(deg3) != 1:
        return None
    center = deg3[0]
    lengths = []
    for nb in tree[center]:
        length = 1
        prev, cur = center, nb
        while True:
            nxts = [w for w in tree[cur] if w != prev]
            if not nxts:
                break
            prev, cur = cur, nxts[0]
            length += 1
        lengths.append(length)
    lengths.sort()
    return lengths


def is_exception_m(tree):
    """True iff the characterization predicts n*(T) = |V(T)|."""
    m = len(tree)
    if m <= 3:
        return True
    max_d = max(len(nb) for nb in tree.values())
    if max_d <= 2:
        return True
    if max_d >= 4:
        return False
    deg3 = [v for v in tree if len(tree[v]) == 3]
    if len(deg3) >= 2:
        return False
    legs = spider_leg_lengths(tree)
    if legs[0] == 1 and legs[1] == 1:
        return True
    if legs == [1, 2, 2]:
        return True
    return False


def closed_form_nstar(tree):
    """Symbol cost predicted by the tree characterization."""
    m = len(tree)
    return m if is_exception_m(tree) else m - 1


def construct_m_embedding(tree):
    """Canonical isometric embedding of any tree on m vertices into S_m."""
    nodes = list(tree.keys())
    m = len(nodes)
    root = nodes[0]
    parent = {root: None}
    order = []
    stack = [root]
    while stack:
        u = stack.pop()
        order.append(u)
        for v in tree[u]:
            if v != parent[u]:
                parent[v] = u
                stack.append(v)
    label = {u: idx for idx, u in enumerate(order[1:], start=1)}
    emb = {}
    for v in nodes:
        ancestors = []
        cur = v
        while cur != root:
            ancestors.append(label[cur])
            cur = parent[cur]
        blocked = set(ancestors)
        emb[v] = tuple(
            [x for x in range(1, m) if x not in blocked] + [m] + sorted(ancestors, reverse=True)
        )
    return emb


def graft_leaf(emb, attach_u, new_w):
    """Leaf-grafting: add symbol n+1 at the right of every old word, and put
    the new leaf at (n+1,) followed by the image of the attachment vertex."""
    n = len(next(iter(emb.values())))
    x = n + 1
    new_emb = {v: perm + (x,) for v, perm in emb.items()}
    new_emb[new_w] = (x,) + emb[attach_u]
    return new_emb


def _component_without_edge(adj, start, banned_a, banned_b):
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        for nb in adj[cur]:
            if (cur == banned_a and nb == banned_b) or (cur == banned_b and nb == banned_a):
                continue
            if nb not in seen:
                seen.add(nb)
                stack.append(nb)
    return seen


def subdivide_edge(adj_sub, emb, u, v, new_w):
    """Edge-subdivision: split edge uv by a new vertex and a new symbol."""
    n = len(next(iter(emb.values())))
    x = n + 1
    side_u = _component_without_edge(adj_sub, u, u, v)
    new_emb = {}
    for node, perm in emb.items():
        if node in side_u:
            new_emb[node] = perm + (x,)
        else:
            new_emb[node] = (x,) + perm
    new_emb[new_w] = (x,) + emb[u]
    new_adj = {k: list(vals) for k, vals in adj_sub.items()}
    new_adj[u].remove(v)
    new_adj[v].remove(u)
    new_adj[u].append(new_w)
    new_adj[v].append(new_w)
    new_adj[new_w] = [u, v]
    return new_adj, new_emb


def extend_by_leaf_grafting(tree, sub_emb):
    """Graft every vertex of T that is not yet embedded, walking outward."""
    emb = dict(sub_emb)
    in_sub = set(emb)
    queue = list(in_sub)
    for u in queue:
        for v in tree[u]:
            if v not in in_sub:
                emb = graft_leaf(emb, u, v)
                in_sub.add(v)
                queue.append(v)
    return emb


def _path_between(tree, x, y):
    parent = {x: None}
    queue = [x]
    for u in queue:
        if u == y:
            break
        for v in tree[u]:
            if v not in parent:
                parent[v] = u
                queue.append(v)
    path = []
    cur = y
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def _spider_legs(tree, center):
    legs = []
    for nb in tree[center]:
        path = [nb]
        prev, cur = center, nb
        while True:
            nxts = [w for w in tree[cur] if w != prev]
            if not nxts:
                break
            prev, cur = cur, nxts[0]
            path.append(cur)
        legs.append(path)
    legs.sort(key=len)
    return legs


def optimal_tree_embedding(tree):
    """Return (n_used, embedding) of T into S_{n*(T)}."""
    m = len(tree)
    deg = {v: len(tree[v]) for v in tree}
    max_d = max(deg.values())

    if is_exception_m(tree):
        return m, construct_m_embedding(tree)

    if max_d >= 4:
        center = next(v for v in tree if deg[v] >= 4)
        nbs = tree[center][:4]
        sub_emb = {center: BASE_K14_EMB[0]}
        for i, nb in enumerate(nbs, start=1):
            sub_emb[nb] = BASE_K14_EMB[i]
        return m - 1, extend_by_leaf_grafting(tree, sub_emb)

    deg3 = [v for v in tree if deg[v] == 3]
    if len(deg3) == 1:
        center = deg3[0]
        legs = _spider_legs(tree, center)
        if len(legs[0]) >= 2:
            sub_emb = {
                center: BASE_S222_EMB[0],
                legs[0][0]: BASE_S222_EMB[1],
                legs[0][1]: BASE_S222_EMB[2],
                legs[1][0]: BASE_S222_EMB[3],
                legs[1][1]: BASE_S222_EMB[4],
                legs[2][0]: BASE_S222_EMB[5],
                legs[2][1]: BASE_S222_EMB[6],
            }
            return m - 1, extend_by_leaf_grafting(tree, sub_emb)
        sub_emb = {
            center: BASE_S123_EMB[0],
            legs[0][0]: BASE_S123_EMB[1],
            legs[1][0]: BASE_S123_EMB[2],
            legs[1][1]: BASE_S123_EMB[3],
            legs[2][0]: BASE_S123_EMB[4],
            legs[2][1]: BASE_S123_EMB[5],
            legs[2][2]: BASE_S123_EMB[6],
        }
        return m - 1, extend_by_leaf_grafting(tree, sub_emb)

    x, y = deg3[0], deg3[1]
    path = _path_between(tree, x, y)
    x_nbs = [v for v in tree[x] if v != path[1]][:2]
    y_nbs = [v for v in tree[y] if v != path[-2]][:2]
    sub_adj = {
        x: [y, x_nbs[0], x_nbs[1]],
        y: [x, y_nbs[0], y_nbs[1]],
        x_nbs[0]: [x],
        x_nbs[1]: [x],
        y_nbs[0]: [y],
        y_nbs[1]: [y],
    }
    sub_emb = {
        x: BASE_H1_EMB[0],
        y: BASE_H1_EMB[1],
        x_nbs[0]: BASE_H1_EMB[2],
        x_nbs[1]: BASE_H1_EMB[3],
        y_nbs[0]: BASE_H1_EMB[4],
        y_nbs[1]: BASE_H1_EMB[5],
    }
    prev_u = x
    for i in range(1, len(path) - 1):
        w = path[i]
        sub_adj, sub_emb = subdivide_edge(sub_adj, sub_emb, prev_u, y, w)
        prev_u = w
    return m - 1, extend_by_leaf_grafting(tree, sub_emb)


def verify_tree_embedding(tree):
    """Construct the optimal embedding and check it from the definition."""
    n_used, emb = optimal_tree_embedding(tree)
    predicted = closed_form_nstar(tree)
    if n_used != predicted:
        raise AssertionError("constructed n=%d disagrees with closed form %d" % (n_used, predicted))
    if len(emb) != len(tree):
        raise AssertionError("embedding does not label every vertex")
    if len(next(iter(emb.values()))) != n_used:
        raise AssertionError("embedding uses the wrong alphabet size")
    if not verify_embedding(tree, emb):
        raise AssertionError("constructed embedding failed the pairwise distance check")
    return n_used, emb


def verify_all_free_trees(m_max=12, m_min=2):
    """Verify the constructive embedding on every free tree with m_min..m_max vertices.

    Returns a list of per-size summaries and the total number of trees checked.
    """
    verify_base_certificates()
    summaries = []
    total = 0
    for m in range(m_min, m_max + 1):
        trees = free_trees(m)
        n_eq_m = 0
        n_eq_m1 = 0
        for tree in trees:
            n_used, _ = verify_tree_embedding(tree)
            if n_used == m:
                n_eq_m += 1
            elif n_used == m - 1:
                n_eq_m1 += 1
            else:
                raise AssertionError("unexpected symbol cost %d for m=%d" % (n_used, m))
        summaries.append(
            {"m": m, "trees": len(trees), "nstar_eq_m": n_eq_m, "nstar_eq_m1": n_eq_m1}
        )
        total += len(trees)
    return summaries, total


def complete_binary_tree(height):
    """Complete binary tree of the given height, rooted at 0."""
    edges = []
    for i in range((1 << height) - 1):
        edges.append((i, 2 * i + 1))
        edges.append((i, 2 * i + 2))
    return make_tree(edges)


def make_Hk(k):
    """Double spider H_k: a path of length k with two pendant leaves at each end."""
    edges = [(i, i + 1) for i in range(k)]
    edges += [(0, k + 1), (0, k + 2), (k, k + 3), (k, k + 4)]
    return make_tree(edges)


def find_m_minus_1_embedding(tree):
    """Search for an embedding into S_{m-1} by unused-symbol relocations.

    Returns the embedding dict, or None if the search exhausts.  This is a
    certificate search, not the constructive algorithm.
    """
    from ulam.core import lcs

    m = len(tree)
    n = m - 1
    dist = all_distances(tree)
    root = 0
    parent = {root: None}
    order = [root]
    for u in order:
        for v in tree[u]:
            if v not in parent:
                parent[v] = u
                order.append(v)
    phi = {root: tuple(range(1, n + 1))}
    used = set()

    def backtrack(idx):
        if idx == m:
            return True
        v = order[idx]
        perm_p = phi[parent[v]]
        for pos in range(n):
            x = perm_p[pos]
            if x in used:
                continue
            rest = perm_p[:pos] + perm_p[pos + 1 :]
            used.add(x)
            for new_pos in range(n):
                if new_pos == pos:
                    continue
                cand = rest[:new_pos] + (x,) + rest[new_pos:]
                if all(lcs(cand, phi[order[j]]) == n - dist[v][order[j]] for j in range(idx)):
                    phi[v] = cand
                    if backtrack(idx + 1):
                        return True
            used.remove(x)
        return False

    if backtrack(1):
        if not verify_embedding(tree, phi):
            raise AssertionError("search returned an invalid embedding")
        return dict(phi)
    return None
