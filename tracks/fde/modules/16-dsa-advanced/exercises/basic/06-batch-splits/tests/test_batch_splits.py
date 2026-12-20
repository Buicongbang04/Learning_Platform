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
FUNC = "count_splits"
MOD = 1_000_000_007


def reference(n, sizes):
    ways = [1] + [0] * n
    for total in range(1, n + 1):
        ways[total] = sum(ways[total - s] for s in sizes if s <= total) % MOD
    return ways[n]


def brute(n, sizes):
    if n == 0:
        return 1
    return sum(brute(n - s, sizes) for s in sizes if s <= n)


@pytest.mark.parametrize(("n", "sizes", "want"), [
    pytest.param(0, [1, 2], 1, id="n-0"),
    pytest.param(0, [], 1, id="n-0-khong-co-co"),
    pytest.param(5, [], 0, id="khong-co-co"),
    pytest.param(4, [1, 2], 5, id="vi-du-de-bai"),
    pytest.param(7, [3], 0, id="khong-chia-het"),
    pytest.param(6, [3], 1, id="mot-cach"),
    pytest.param(10, [2, 5, 3], 14, id="ba-co"),
    pytest.param(5000, [1, 2], reference(5000, [1, 2]), id="lon-modulo"),
])
def test_cases(n, sizes, want):
    assert fdedsa.call(runner, sol().count_splits, n, sizes) == want


def test_random_against_brute_force():
    rng = random.Random(1606)
    cases = [(rng.randint(0, 18), rng.sample(range(1, 7), rng.randint(0, 3))) for _ in range(300)]
    got = fdedsa.call(each, sol().count_splits, cases)
    for (n, sizes), answer in zip(cases, got):
        assert answer == brute(n, sizes) % MOD, (n, sizes)


def make_input(n):
    return n, [1, 2, 4, 8, 16]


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
