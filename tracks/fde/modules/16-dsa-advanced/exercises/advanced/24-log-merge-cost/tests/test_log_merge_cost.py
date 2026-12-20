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
FUNC = "merge_cost"


def brute(sizes):
    if len(sizes) <= 1:
        return 0
    return min(brute(sizes[:k]) + brute(sizes[k:]) for k in range(1, len(sizes))) + sum(sizes)


def reference(sizes):
    n = len(sizes)
    prefix = [0]
    for s in sizes:
        prefix.append(prefix[-1] + s)
    cost = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            cost[i][j] = min(cost[i][k] + cost[k + 1][j] for k in range(i, j)) + prefix[j + 1] - prefix[i]
    return cost[0][n - 1] if n else 0


@pytest.mark.parametrize(("sizes", "want"), [
    pytest.param([], 0, id="rong"),
    pytest.param([7], 0, id="mot-tep"),
    pytest.param([3, 4], 7, id="hai-tep"),
    pytest.param([40, 10, 30, 20], 200, id="vi-du-de-bai"),
    pytest.param([1, 1, 100], 104, id="gop-nho-truoc"),
    pytest.param([3, 2, 2, 3], 20, id="tham-lam-cap-nho-nhat-chua-chac-toi-uu"),
])
def test_cases(sizes, want):
    assert fdedsa.call(runner, sol().merge_cost, sizes) == want


def test_invalid_size():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().merge_cost, [3, 0, 2])


def test_random_against_brute_force():
    rng = random.Random(1624)
    cases = [([rng.randint(1, 50) for _ in range(rng.randint(0, 8))],) for _ in range(300)]
    got = fdedsa.call(each, sol().merge_cost, cases)
    for (sizes,), answer in zip(cases, got):
        assert answer == brute(sizes), sizes


def make_input(n):
    rng = random.Random(n)
    return ([rng.randint(1, 10_000) for _ in range(n)],)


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
