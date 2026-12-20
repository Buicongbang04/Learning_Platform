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
FUNC = "drift_ops"


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (x != y)))
    return row[-1]


def valid(expected, actual, got, want=None):
    cost, ops = got[0], [tuple(op) for op in got[1]]
    before, after, paid = [], [], 0
    for op in ops:
        if op[0] == "keep" and len(op) == 2:
            before.append(op[1])
            after.append(op[1])
        elif op[0] == "sub" and len(op) == 3:
            before.append(op[1])
            after.append(op[2])
            paid += 1
        elif op[0] == "del" and len(op) == 2:
            before.append(op[1])
            paid += 1
        elif op[0] == "ins" and len(op) == 2:
            after.append(op[1])
            paid += 1
        else:
            return False
    best = distance(expected, actual) if want is None else want
    return before == expected and after == actual and paid == cost == best


@pytest.mark.parametrize(("expected", "actual"), [
    pytest.param([], [], id="ca-hai-rong"),
    pytest.param([], ["tls=on"], id="chi-them"),
    pytest.param(["tls=on"], [], id="chi-xoa"),
    pytest.param(["port=80", "tls=on", "log=info"], ["port=80", "tls=off", "log=info"], id="vi-du-de-bai"),
    pytest.param(["a", "b", "c", "d"], ["b", "c", "d", "e"], id="lech-mot-vi-tri"),
    pytest.param(["x", "x", "y"], ["y", "x", "x"], id="lap-token"),
    pytest.param(["mật_khẩu=***", "vùng=hn"], ["vùng=hcm"], id="unicode"),
])
def test_cases(expected, actual):
    assert valid(expected, actual, fdedsa.call(runner, sol().drift_ops, expected, actual))


def test_long_files_need_iteration():
    expected = [f"k{i}=v" for i in range(1100)]
    actual = [f"k{i}=changed" if i % 100 == 0 else line for i, line in enumerate(expected)]
    assert valid(expected, actual, fdedsa.call(runner, sol().drift_ops, expected, actual), want=11)


def test_random_against_brute_force():
    rng = random.Random(1623)
    cases = [([rng.choice("abc") for _ in range(rng.randint(0, 9))], [rng.choice("abc") for _ in range(rng.randint(0, 9))])
             for _ in range(300)]
    got = fdedsa.call(each, sol().drift_ops, cases)
    for (expected, actual), answer in zip(cases, got):
        assert valid(expected, actual, answer), (expected, actual)


def make_input(n):
    expected = [f"key_{i}=v{i}" for i in range(n)]
    actual = [f"key_{i}=drift{i}" if i % 10 == 0 else line for i, line in enumerate(expected)]
    return expected, actual


def check_big(n, got):
    return valid(*make_input(n), got, want=(n + 9) // 10)


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
