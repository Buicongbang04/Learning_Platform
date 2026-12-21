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
FUNC = "top_codes"


def brute(reports, k):
    totals = {}
    for code, count in reports:
        totals[code] = totals.get(code, 0) + count
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:max(k, 0)]


@pytest.mark.parametrize(("reports", "k", "want"), [
    pytest.param([], 3, [], id="rong"),
    pytest.param([("E1", 5)], 1, [("E1", 5)], id="mot-ma"),
    pytest.param([("E1", 5), ("E2", 9), ("E1", 7)], 1, [("E1", 12)], id="cong-qua-site"),
    pytest.param([("E1", 5), ("E2", 9)], 5, [("E2", 9), ("E1", 5)], id="k-lon-hon-so-ma"),
    pytest.param([("E1", 5)], 0, [], id="k-0"),
    pytest.param([("B", 3), ("A", 3), ("C", 3)], 2, [("A", 3), ("B", 3)], id="hoa-theo-ma"),
    pytest.param([("E1", 0), ("E2", 0)], 1, [("E1", 0)], id="dem-0"),
    pytest.param([("lỗi-ổ-đĩa", 4), ("磁盘", 4)], 2, [("lỗi-ổ-đĩa", 4), ("磁盘", 4)], id="unicode"),
])
def test_cases(reports, k, want):
    assert [tuple(x) for x in fdedsa.call(runner, sol().top_codes, reports, k)] == want


def test_random_against_brute_force():
    rng = random.Random(1604)
    cases = [([(f"E{rng.randint(1, 9)}", rng.randint(0, 5)) for _ in range(rng.randint(0, 30))], rng.randint(-1, 6))
             for _ in range(300)]
    got = fdedsa.call(each, sol().top_codes, cases)
    for (reports, k), answer in zip(cases, got):
        assert [tuple(x) for x in answer] == brute(reports, k)


def make_input(n):
    rng = random.Random(n)
    return [(f"E{rng.randrange(2 * n // 3):06d}", rng.randint(1, 50)) for _ in range(n)], 2000


def check_big(n, got):
    return [tuple(x) for x in got] == brute(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
