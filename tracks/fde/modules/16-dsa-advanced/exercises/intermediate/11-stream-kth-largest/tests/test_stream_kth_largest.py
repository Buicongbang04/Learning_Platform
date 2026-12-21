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
FUNC = "running_kth"
WINDOW = 200_000


def brute(values, k):
    out = []
    for i in range(len(values)):
        seen = sorted(values[:i + 1], reverse=True)
        out.append(seen[k - 1] if len(seen) >= k else None)
    return out


@pytest.mark.parametrize(("values", "k", "want"), [
    pytest.param([], 2, [], id="rong"),
    pytest.param([5], 1, [5], id="k-1"),
    pytest.param([5], 2, [None], id="chua-du-k"),
    pytest.param([120, 340, 90, 500, 410], 2, [None, 120, 120, 340, 410], id="vi-du-de-bai"),
    pytest.param([7, 7, 7], 2, [None, 7, 7], id="trung"),
    pytest.param([-3, -1, -2], 3, [None, None, -3], id="so-am"),
    pytest.param([1, 2, 3, 4], 4, [None, None, None, 1], id="k-bang-do-dai"),
])
def test_cases(values, k, want):
    assert fdedsa.call(runner, sol().running_kth, values, k) == want


@pytest.mark.parametrize("k", [0, -1])
def test_invalid_k(k):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().running_kth, [1, 2], k)


def test_random_against_brute_force():
    rng = random.Random(1611)
    cases = [([rng.randint(-20, 20) for _ in range(rng.randint(0, 25))], rng.randint(1, 6)) for _ in range(300)]
    got = fdedsa.call(each, sol().running_kth, cases)
    for (values, k), answer in zip(cases, got):
        assert answer == brute(values, k), (values, k)


def make_input(n):
    rng = random.Random(n)
    return [rng.randrange(10**9) for _ in range(n)], WINDOW


def check_big(n, got):
    values, k = make_input(n)
    return len(got) == n and got[k - 2] is None and got[-1] == sorted(values, reverse=True)[k - 1]


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
