import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def ts(second):
    day, rest = divmod(second, 86400)
    return f"2026-12-{day + 1:02d}T{rest // 3600:02d}:{rest % 3600 // 60:02d}:{rest % 60:02d}Z"


def reference(a, b):
    return sorted(a + b, key=lambda line: line[0])


A = [(ts(1), "api start"), (ts(5), "api err")]
B = [(ts(1), "wk start"), (ts(3), "wk job")]


@pytest.mark.parametrize(("a", "b", "want"), [
    pytest.param([], [], [], id="ca-hai-rong"),
    pytest.param(A, [], A, id="b-rong"),
    pytest.param([], B, B, id="a-rong"),
    pytest.param([(ts(2), "a")], [(ts(1), "b")], [(ts(1), "b"), (ts(2), "a")], id="mot-dong-moi-ben"),
    pytest.param(A, B, [A[0], B[0], B[1], A[1]], id="vi-du-de-bai"),
    pytest.param([(ts(4), "a1"), (ts(4), "a2")], [(ts(4), "b1"), (ts(4), "b2")],
                 [(ts(4), "a1"), (ts(4), "a2"), (ts(4), "b1"), (ts(4), "b2")], id="trung-ts"),
    pytest.param([(ts(1), "a")], [(ts(7), "b"), (ts(9), "c")], [(ts(1), "a"), (ts(7), "b"), (ts(9), "c")], id="tach-roi"),
    pytest.param([(ts(2), "lỗi kết nối 数据库")], [(ts(2), "réessayer")],
                 [(ts(2), "lỗi kết nối 数据库"), (ts(2), "réessayer")], id="unicode"),
])
def test_cases(a, b, want):
    assert fdedsa.call(sol().merge_logs, a, b) == want


def test_random_against_brute_force():
    rng = random.Random(1506)
    cases = []
    for _ in range(300):
        a = sorted((ts(rng.randint(0, 10)), f"a{k}") for k in range(rng.randint(0, 8)))
        b = sorted((ts(rng.randint(0, 10)), f"b{k}") for k in range(rng.randint(0, 8)))
        cases.append((a, b))
    got = fdedsa.call(each, sol().merge_logs, cases)
    for (a, b), answer in zip(cases, got):
        assert answer == reference(a, b), f"a={a}, b={b}"


def make_input(n):
    return [(ts(2 * i), "api") for i in range(n)], [(ts(2 * i + 1), "worker") for i in range(n)]


def test_perf():
    p = PERF["merge_logs"]
    fdedsa.check_perf(sol().merge_logs, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: len(got) == 2 * p["n"] and got[1][1] == "worker" and got[-1][1] == "worker")


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["merge_logs"]
    fdedsa.expect_rejected(ex.module("naive.py").merge_logs, make_input, units=p["units"], n=p["n"])
