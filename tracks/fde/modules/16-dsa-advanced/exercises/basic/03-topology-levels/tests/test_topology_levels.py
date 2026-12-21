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
FUNC = "level_order"


class Item:
    __slots__ = ("name", "children")

    def __init__(self, name, children=()):
        self.name = name
        self.children = list(children)


def brute(root):
    levels = {}

    def walk(node, depth):
        levels.setdefault(depth, []).append(node.name)
        for child in node.children:
            walk(child, depth + 1)

    if root is not None:
        walk(root, 0)
    return [levels[d] for d in sorted(levels)]


def random_tree(rng, size):
    nodes = [Item("core")]
    for i in range(1, size):
        child = Item(f"sw{i}")
        rng.choice(nodes).children.append(child)
        nodes.append(child)
    return nodes[0]


SITE = Item("core", [Item("dist-a", [Item("acc-1"), Item("acc-2")]), Item("dist-b", [Item("acc-3")])])


@pytest.mark.parametrize(("tree", "want"), [
    pytest.param(None, [], id="rong"),
    pytest.param(Item("core"), [["core"]], id="mot-node"),
    pytest.param(SITE, [["core"], ["dist-a", "dist-b"], ["acc-1", "acc-2", "acc-3"]], id="vi-du-de-bai"),
    pytest.param(Item("r", [Item("a", [Item("a1")]), Item("b"), Item("c", [Item("c1", [Item("c2")])])]),
                 [["r"], ["a", "b", "c"], ["a1", "c1"], ["c2"]], id="nhanh-lech"),
    pytest.param(Item("lõi", [Item("tầng-2"), Item("tầng-2")]), [["lõi"], ["tầng-2", "tầng-2"]], id="unicode-trung-ten"),
])
def test_cases(tree, want):
    assert fdedsa.call(runner, sol().level_order, tree) == want


def test_random_against_brute_force():
    rng = random.Random(1603)
    cases = [(random_tree(rng, rng.randint(1, 80)),) for _ in range(200)]
    got = fdedsa.call(each, sol().level_order, cases)
    for (tree,), answer in zip(cases, got):
        assert answer == brute(tree)


def make_input(n):
    half = n // 2
    return (Item("core", [Item(f"sw{i}", [Item(f"ap{i}")] if i < half - 1 else []) for i in range(half)]),)


def check_big(n, got):
    half = n // 2
    return [len(level) for level in got] == [1, half, half - 1] and got[2][-1] == f"ap{half - 2}"


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
