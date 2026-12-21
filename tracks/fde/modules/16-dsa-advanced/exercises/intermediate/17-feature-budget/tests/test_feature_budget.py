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
FUNC = "pick_features"
BUDGET = 10_000


def optimum(features, budget):
    best = [0] * (budget + 1)
    for _name, days, value in features:
        for b in range(budget, days - 1, -1):
            best[b] = max(best[b], best[b - days] + value)
    return best[budget]


def valid(features, budget, got):
    value, names = got
    table = {name: (days, v) for name, days, v in features}
    order = [name for name, _d, _v in features]
    return (len(set(names)) == len(names) and all(n in table for n in names)
            and names == sorted(names, key=order.index)
            and sum(table[n][0] for n in names) <= budget
            and sum(table[n][1] for n in names) == value == optimum(features, budget))


F = [("sso", 5, 40), ("audit-log", 3, 25), ("export-pdf", 4, 30), ("dark-mode", 2, 5)]


@pytest.mark.parametrize(("features", "budget"), [
    pytest.param([], 10, id="khong-tinh-nang"),
    pytest.param(F, 0, id="ngan-sach-0"),
    pytest.param(F, 7, id="vi-du-de-bai"),
    pytest.param(F, 100, id="du-het"),
    pytest.param([("a", 6, 10), ("b", 5, 6), ("c", 5, 6)], 10, id="tham-lam-ti-le-sai"),
    pytest.param([("x", 3, 0), ("y", 3, 0)], 6, id="gia-tri-0"),
    pytest.param([("đăng-nhập-một-lần", 4, 9)], 4, id="unicode-vua-khit"),
])
def test_cases(features, budget):
    got = fdedsa.call(runner, sol().pick_features, features, budget)
    assert valid(features, budget, (got[0], list(got[1]))), got


@pytest.mark.parametrize(("features", "budget"), [([("a", 0, 5)], 3), ([("a", 2, 5)], -1), ([("a", 2, 5), ("a", 1, 1)], 3)])
def test_invalid_input(features, budget):
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().pick_features, features, budget)


def test_random_against_brute_force():
    rng = random.Random(1617)
    cases = [([(f"f{i}", rng.randint(1, 9), rng.randint(0, 30)) for i in range(rng.randint(0, 10))], rng.randint(0, 30))
             for _ in range(300)]
    got = fdedsa.call(each, sol().pick_features, cases)
    for (features, budget), (value, names) in zip(cases, got):
        assert valid(features, budget, (value, list(names))), (features, budget)


def make_input(n):
    rng = random.Random(n)
    return [(f"feat-{i:03d}", rng.randint(20, 400), rng.randint(1, 1000)) for i in range(n)], BUDGET


def check_big(n, got):
    return valid(*make_input(n), (got[0], list(got[1])))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
