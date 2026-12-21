import random
import sys

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
RECURSION_LIMIT = 1000


def sol():
    return ex.module("solution.py")


def refuse_recursion_limit(limit):
    raise RuntimeError("Bộ chấm khoá giới hạn đệ quy ở 1.000 tầng; không đổi được trong lúc chấm")


def lock_recursion():
    if sys.setrecursionlimit is not refuse_recursion_limit:
        sys.setrecursionlimit(RECURSION_LIMIT)
        sys.setrecursionlimit = refuse_recursion_limit


def runner(func, *args):
    lock_recursion()
    return func(*args)


def each(func, cases):
    lock_recursion()
    return [func(*case) for case in cases]
FUNC = "config_depth"


class Item:
    __slots__ = ("name", "children")

    def __init__(self, name, children=()):
        self.name = name
        self.children = list(children)


def chain(depth):
    root = node = Item("k0")
    for i in range(1, depth):
        child = Item(f"k{i}")
        node.children.append(child)
        node = child
    return root


def brute(node):
    return 0 if node is None else 1 + max((brute(c) for c in node.children), default=0)


def random_tree(rng, size):
    nodes = [Item("root")]
    for i in range(1, size):
        child = Item(f"n{i}")
        rng.choice(nodes).children.append(child)
        nodes.append(child)
    return nodes[0]


@pytest.mark.parametrize(("tree", "want"), [
    pytest.param(None, 0, id="rong"),
    pytest.param(Item("root"), 1, id="mot-node"),
    pytest.param(Item("root", [Item("a"), Item("b"), Item("c")]), 2, id="rong-ngang"),
    pytest.param(Item("root", [Item("a", [Item("a1", [Item("a2")])]), Item("b")]), 4, id="nhanh-lech"),
    pytest.param(Item("máy", [Item("dịch-vụ", [Item("cổng")])]), 3, id="unicode"),
    pytest.param(chain(5000), 5000, id="chuoi-5000-tang"),
])
def test_cases(tree, want):
    assert fdedsa.call(runner, sol().config_depth, tree) == want


def test_random_against_brute_force():
    rng = random.Random(1601)
    cases = [(random_tree(rng, rng.randint(1, 60)),) for _ in range(200)]
    got = fdedsa.call(each, sol().config_depth, cases)
    for (tree,), answer in zip(cases, got):
        assert answer == brute(tree)


def make_input(n):
    root = node = Item("k0", [Item("v0")])
    for i in range(1, n // 2):
        child = Item(f"k{i}", [Item(f"v{i}")])
        node.children.append(child)
        node = child
    return (root,)


def check_big(n, got):
    return got == n // 2 + 1


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
