"""Fast checks of the computational claims.  Run with: python -m pytest tests"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from verification.cubes import verify_even_cycle, verify_hypercube
from verification.fp_codes import verify_algebraic, verify_lower_half, verify_quadratic
from verification.optimal import (
    closed_form_nstar,
    verify_all_free_trees,
    verify_base_certificates,
    verify_tree_embedding,
)
from ulam.trees import free_trees, make_tree


def test_base_certificates():
    results = verify_base_certificates()
    assert [name for name, _, _ in results] == ["K_{1,4}", "H_1", "S(1,2,3)", "S(2,2,2)"]


def test_free_trees_through_nine():
    summaries, total = verify_all_free_trees(m_max=9)
    assert total == sum(len(free_trees(m)) for m in range(2, 10))
    assert summaries[-1]["m"] == 9


def test_exception_trees_need_m_symbols():
    path = make_tree([(0, 1), (1, 2), (2, 3), (3, 4)])
    spider_112 = make_tree([(0, 1), (0, 2), (0, 3), (3, 4)])
    spider_122 = make_tree([(0, 1), (0, 2), (2, 3), (0, 4), (4, 5)])
    for tree in (path, spider_112, spider_122):
        assert closed_form_nstar(tree) == len(tree)
        n_used, _ = verify_tree_embedding(tree)
        assert n_used == len(tree)


def test_typical_tree_embeds_in_m_minus_one():
    tree = make_tree([(0, 1), (0, 2), (0, 3), (0, 4)])
    assert closed_form_nstar(tree) == 4
    n_used, emb = verify_tree_embedding(tree)
    assert n_used == 4
    assert len(emb) == 5


def test_fp_product_code():
    result = verify_algebraic(23, 2)
    assert result["ok"]
    assert result["size"] > 0


def test_fp_lower_half_and_quadratic():
    assert verify_lower_half(101, 2, 2)["ok"]
    assert verify_quadratic()["ok"]


def test_hypercube_and_cycle():
    ok, nverts, msg = verify_hypercube(5)
    assert ok, msg
    assert nverts == 16
    ok, msg = verify_even_cycle(4)
    assert ok, msg


def test_c_solvers_small_table():
    from verification.csolver import compiler, verify_small_tables

    if compiler() is None:
        return
    reports = verify_small_tables(include_n7=False)
    values = {(kind, n, ell, d): au for kind, n, ell, d, au, _ in reports}
    assert values[("exact", 6, 2, 3)] == 11
    assert values[("bounded", 6, 2, 3)] == 11
