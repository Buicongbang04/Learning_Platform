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
FUNC = "min_nodes"


def reference(capacities, target):
    if target <= 0:
        return 0
    if not capacities:
        return -1
    best = [0] + [0] * target
    for t in range(1, target + 1):
        best[t] = 1 + min(best[max(0, t - c)] for c in capacities)
    return best[target]


def brute(capacities, target):
    if target <= 0:
        return 0
    if not capacities:
        return -1
    count, reach = 0, {0}
    while True:
        count += 1
        reach = {min(target, s + c) for s in reach for c in capacities}
        if target in reach:
            return count


@pytest.mark.parametrize(("capacities", "target", "want"), [
    pytest.param([4, 8], 0, 0, id="target-0"),
    pytest.param([], 5, -1, id="khong-co-loai"),
    pytest.param([7], 20, 3, id="mot-loai-du-thua"),
    pytest.param([1, 3, 4], 6, 2, id="tham-lam-sai"),
    pytest.param([40, 24, 80], 100, 2, id="vi-du-de-bai"),
    pytest.param([5, 5, 9], 9, 1, id="loai-trung"),
    pytest.param([3], 9, 3, id="vua-khit"),
])
def test_cases(capacities, target, want):
    assert fdedsa.call(runner, sol().min_nodes, capacities, target) == want


def test_invalid_capacity():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().min_nodes, [4, 0], 10)


def test_random_against_brute_force():
    rng = random.Random(1615)
    cases = [(rng.sample(range(1, 30), rng.randint(0, 4)), rng.randint(-2, 120)) for _ in range(300)]
    got = fdedsa.call(each, sol().min_nodes, cases)
    for (capacities, target), answer in zip(cases, got):
        assert answer == brute(capacities, target), (capacities, target)


def make_input(n):
    return [97, 131, 149, 173, 191, 211, 227, 241], n


def check_big(n, got):
    return got == reference(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
