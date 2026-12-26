# Ulam: constant-weight codes and tree embeddings in the Ulam metric

Companion repository for the paper *Constant-weight codes and isometric tree
embeddings in the Ulam metric*.  The code is self-contained: the library and
the verification scripts use only the Python 3 standard library.  The exact
small-`n` code sizes are computed by two optional C programs.

The Ulam distance between two permutations of `[n] = {1, ..., n}` is

```
d_U(s, t) = 2 (n - LCS(s, t)),
```

where `LCS` is the length of a longest common subsequence.  Every distance is
even.  A single relocation of one value has length 2.  A permutation of weight
`ell` is a permutation with `LIS = n - ell`; two such permutations lie at
distance at most `4 ell`.  Several scripts also speak of the LCS-gap
`n - LCS`, which is half the Ulam distance.

An isometric embedding of a tree `T` into `(S_n, d_U)` sends vertices to
permutations so that `d_U(phi(u), phi(v)) = 2 d_T(u, v)`.  The symbol cost
`n*(T)` is the least such `n`.

## Layout

| Path | Contents |
| --- | --- |
| `ulam/` | library: distances, constructions, capacity `T(n, ell)`, trees, embedding search |
| `examples/` | six short worked examples for the library |
| `scripts/census.py` | exhaustive `n*` sweep by the search procedures |
| `verification/` | certified checks of the computational claims |
| `verification/codes/` | explicit `F_p` codes and related slot constructions |
| `verification/trees/` | base certificates, the tree characterization, double-spider tables |
| `verification/embeddings/` | `Q_{n-1}`, even cycles, and supporting censuses |
| `verification/solvers/` | exact C clique solvers for `A_U(n, ell, d)` |
| `verification/run_all.py` | one-command master runner |
| `tests/` | unit tests for the library and the verification claims |

## Theorem-to-script mapping

| Claim | What is checked | Script |
| --- | --- | --- |
| Scale-two Ulam metric | `d_U = 2(n - LCS)`; weight-`ell` words have distance at most `4 ell` from each other | `examples/01_distances.py`, `ulam/core.py` |
| Maximally separated constant-weight codes | reversal pair and block family | `examples/03_constructions.py` |
| Exact capacity `T(n, ell)` | exhaustive search for small `n` | `examples/02_capacity.py` |
| Exact `A_U(n, ell, d)` | maximum clique on the weight-`ell` layer; `d` is the LCS-gap | `verification/solvers/run_small_table.py` |
| Explicit `F_p` codes | product slots, lower-half roots, root-free quadratics | `verification/codes/verify_alg.py`, `verify_lower_half.py`, `verify_quad.py`, `verify_scale.py` |
| Spider embedding | `S(d, ell)` into `S_{ell d}` | `examples/04_spider.py` |
| Base certificates | `K_{1,4}`, `H_1`, `S(1,2,3)`, `S(2,2,2)` embed into `S_{m-1}` | `verification/trees/verify_characterization.py` |
| Tree characterization | `n*(T) = m` iff `T` is a path, `S(1,1,c)`, or `S(1,2,2)`; otherwise `n*(T) = m-1` | `verification/trees/verify_characterization.py` |
| All 986 free trees with `m <= 12` | constructive `O(m^2)` embedding, rechecked from the definition | `verification/embeddings/verify_grand_theorem.py` |
| Double-spider tables | closed-form `n*` versus `max n*(DS_uv)` | `verification/trees/verify_ds_and_tables.py` |
| Hypercube and partial cubes | valley embedding of `Q_{n-1}` into `S_n`; even cycles `C_{2r}` into `S_{r+1}` | `verification/embeddings/verify_partial_cubes.py` |

The scripts under `verification/codes/test_*.py` and
`verification/embeddings/exp*.py` record supporting experiments.  They are
not required for the certified claims.

## Prerequisites

* Python 3.9 or later.  No third-party packages are required.
* Optional: `gcc`, `clang`, or `cc`, to build the exact C solvers.
* Optional: `pytest`, to run `python -m pytest tests`.  The same tests also
  run as ordinary scripts.

## Quick start

```bash
git clone https://github.com/sarwanpasha/Ulam.git
cd Ulam
python examples/01_distances.py
python tests/test_basic.py
python verification/run_all.py
```

```python
from ulam import lcs, ulam, block_family, is_max_separated_code, exact_capacity, make_tree, n_star, edge_bound

ulam((3, 1, 2, 5, 4), (1, 2, 3, 4, 5))          # 4
fam = block_family(10, 3)                        # 3 permutations of [10] of weight 3
is_max_separated_code(fam, 3)                    # (True, 'ok')
exact_capacity(8, 2)                             # 4  (= floor(8/2))
TA = make_tree([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (0, 7)])
edge_bound(TA), n_star(TA)                       # (6, 7): the edge-local bound is strict
```

## Minimum working examples

### Distances and weight

```bash
python examples/01_distances.py
```

Expected output begins:

```
LCS(a, b)          = 3
d_U(a, b)          = 4
weight(a)          = 2
```

### Exact capacity

```bash
python examples/02_capacity.py
```

Expected values include `T(8, 2) = 4` and `T(5, 1) = 5`.

### Library constructions

```bash
python examples/03_constructions.py
python examples/04_spider.py
```

Both scripts check the constructions from the definition and print `all pass`.

### Base certificates and the 986-tree census

```bash
python verification/trees/verify_characterization.py
```

Expected output includes:

```
=== Base certificates ===
  K_{1,4}: m=5, embedding into S_4 verified
  H_1: m=6, embedding into S_5 verified
  S(1,2,3): m=7, embedding into S_6 verified
  S(2,2,2): m=7, embedding into S_6 verified
...
m=12: 551 trees  (n*=m: 2, n*=m-1: 549)
TOTAL VERIFIED: 986 free trees
```

The same census can be run with

```bash
python verification/embeddings/verify_grand_theorem.py
```

### Explicit `F_p` codes

```bash
python verification/codes/verify_alg.py
python verification/codes/verify_lower_half.py
python verification/codes/verify_quad.py
```

Expected output for the product-slot code includes a line of the form

```
p=23 ell=2 (c1=8, c2=12): |C|=    7 / C(p,ell)=   253 | bad_wt=0 bad_dist=0 [all 21 pairs]
```

and the quadratic check prints `bad_wt=0, bad_dist=0`.

### Hypercubes and even cycles

```bash
python verification/embeddings/verify_partial_cubes.py
```

Expected output includes:

```
n=7, Q_6 (64 verts): isometric = True
C_14 in S_8: isometric = True
```

### Exact small-n code sizes

Build the solvers, then run the table:

```bash
make -C verification/solvers
python verification/solvers/run_small_table.py
./verification/solvers/ulam_clique 6 2 3 1
```

The last command prints an optimal weight-2 code in `S_6` with minimum
LCS-gap 3 (minimum Ulam distance 6):

```
n=6 ell=2 d=3 (r=1) |S_U|=181 A_U=11 nodes=...
```

The bounded-weight solver is `verification/solvers/ulam_clique_bounded`.
Both programs accept `n ell d [print_code] [node_limit]`.  Here `d` is the
minimum LCS-gap, so the minimum Ulam distance is `2d`.  A trailing `+` on
`A_U` means the node limit was reached and the printed size is a lower bound.

Known exact values used as regression checks include:

| Solver | `n` | `ell` | `d` | `A_U` |
| --- | --- | --- | --- | --- |
| exact weight | 5 | 2 | 3 | 4 |
| exact weight | 6 | 2 | 3 | 11 |
| exact weight | 6 | 2 | 4 | 3 |
| bounded weight | 5 | 2 | 2 | 18 |
| bounded weight | 6 | 2 | 3 | 11 |

## Full verification suite

```bash
python verification/run_all.py           # certified claims, including all 986 trees
python verification/run_all.py --quick   # same claims with the tree census cut at m=9
python verification/run_all.py --full    # also runs the supporting experiments and A_U(7,2,3)
python -m pytest tests                   # library tests and a fast subset of the claims
```

The default master runner compiles the C solvers if a compiler is present
and exits with status 0 only when every certified check passes.

## Library examples and search

| Script | What it shows | Time |
| --- | --- | --- |
| `examples/01_distances.py` | distance, weight, defects, disagreement graph | instant |
| `examples/02_capacity.py` | exact capacities `T(n, ell)` for small `n` | seconds |
| `examples/03_constructions.py` | reversal pair and block family | seconds |
| `examples/04_spider.py` | spider embedding, checked pairwise | seconds |
| `examples/05_tree_symbol_cost.py` | two trees on 8 vertices with `n* = 7` | about 2 minutes |
| `examples/06_small_census.py` | `n*` for every tree with at most 6 vertices | seconds |
| `scripts/census.py 7` | search-based census through 7 vertices | under a minute |

The search procedures `embed_A` and `embed_B` remain in `ulam/embed.py`.
They are independent of the constructive `O(m^2)` algorithm and are useful
as a second opinion on small trees.  Every embedding returned by either
search, or by the constructive algorithm, is rechecked from the definition.

## How the constructive embedding works

* If `T` is a path, a spider `S(1,1,c)`, or `S(1,2,2)`, the canonical
  `m`-embedding sends each vertex to a word whose reversed suffix records
  the path from the root.
* Otherwise `T` contains one of the four base trees.  The corresponding
  certificate is copied onto that minor, internal edges of a double spider
  are subdivided, and every remaining vertex is attached by leaf grafting.
* Leaf grafting adds a new largest symbol at the right of every existing
  word and places the new leaf at that symbol followed by the image of its
  neighbour.

## License

MIT, see `LICENSE`.
