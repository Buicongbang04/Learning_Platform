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
FUNC = "is_valid_bst"


class Entry:
    __slots__ = ("key", "left", "right")

    def __init__(self, key, left=None, right=None):
        self.key, self.left, self.right = key, left, right


def build(keys):
    root = None
    for key in keys:
        if root is None:
            root = Entry(key)
            continue
        node = root
        while True:
            side = "left" if key < node.key else "right"
            if getattr(node, side) is None:
                setattr(node, side, Entry(key))
                break
            node = getattr(node, side)
    return root


def brute(node, lo=None, hi=None):
    if node is None:
        return True
    if (lo is not None and node.key <= lo) or (hi is not None and node.key >= hi):
        return False
    return brute(node.left, lo, node.key) and brute(node.right, node.key, hi)


def spine(depth):
    root = node = Entry(0)
    for i in range(1, depth):
        node.right = Entry(2 * i, left=Entry(2 * i - 1))
        node = node.right
    return root


GRANDCHILD = Entry(10, Entry(5, Entry(1), Entry(12)), Entry(15))


@pytest.mark.parametrize(("tree", "want"), [
    pytest.param(None, True, id="rong"),
    pytest.param(Entry(7), True, id="mot-node"),
    pytest.param(build([8, 3, 10, 1, 6, 14, 4, 7, 13]), True, id="hop-le"),
    pytest.param(Entry(5, Entry(5)), False, id="trung-khoa-ben-trai"),
    pytest.param(Entry(5, None, Entry(5)), False, id="trung-khoa-ben-phai"),
    pytest.param(GRANDCHILD, False, id="chau-vi-pham-to-tien"),
    pytest.param(build([-5, -10, 0, -7]), True, id="so-am"),
    pytest.param(spine(3000), True, id="lech-sau-3000-tang"),
])
def test_cases(tree, want):
    assert fdedsa.call(runner, sol().is_valid_bst, tree) is want


def test_random_against_brute_force():
    rng = random.Random(1602)
    cases = []
    for _ in range(300):
        tree = build(rng.sample(range(-50, 50), rng.randint(0, 25)))
        nodes = []
        stack = [tree] if tree else []
        while stack:
            node = stack.pop()
            nodes.append(node)
            stack += [c for c in (node.left, node.right) if c]
        if nodes and rng.random() < 0.6:
            rng.choice(nodes).key = rng.randint(-50, 50)
        cases.append((tree,))
    got = fdedsa.call(each, sol().is_valid_bst, cases)
    for (tree,), answer in zip(cases, got):
        assert answer is brute(tree)


def make_input(n):
    return (spine(n // 2),)


def check_big(n, got):
    return got is True


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
