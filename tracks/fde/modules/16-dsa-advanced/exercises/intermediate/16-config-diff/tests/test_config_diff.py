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
FUNC = "config_diff"


def lcs_length(old, new):
    row = [0] * (len(new) + 1)
    for a in old:
        prev, row = row, [0]
        for j, b in enumerate(new):
            row.append(prev[j] + 1 if a == b else max(prev[j + 1], row[j]))
    return row[-1]


def valid(old, new, ops):
    if any(not isinstance(op, (tuple, list)) or len(op) != 2 or op[0] not in (" ", "-", "+") for op in ops):
        return False
    kept_old = [line for op, line in ops if op in (" ", "-")]
    kept_new = [line for op, line in ops if op in (" ", "+")]
    return kept_old == old and kept_new == new and sum(op == " " for op, _ in ops) == lcs_length(old, new)


@pytest.mark.parametrize(("old", "new"), [
    pytest.param([], [], id="ca-hai-rong"),
    pytest.param([], ["port: 80"], id="chi-them"),
    pytest.param(["port: 80"], [], id="chi-xoa"),
    pytest.param(["a", "b", "c"], ["a", "b", "c"], id="giong-het"),
    pytest.param(["host: x", "port: 80", "tls: off"], ["host: x", "port: 443", "tls: off"], id="vi-du-de-bai"),
    pytest.param(["a", "b", "a", "b"], ["b", "a", "b", "a"], id="lap-dong"),
    pytest.param(["# cấu hình", "mật_khẩu: ***"], ["# cấu hình mới", "mật_khẩu: ***"], id="unicode"),
])
def test_cases(old, new):
    ops = fdedsa.call(runner, sol().config_diff, old, new)
    assert valid(old, new, [tuple(op) for op in ops]), ops


def test_random_against_brute_force():
    rng = random.Random(1616)
    cases = [([rng.choice("abcd") for _ in range(rng.randint(0, 12))], [rng.choice("abcd") for _ in range(rng.randint(0, 12))])
             for _ in range(300)]
    got = fdedsa.call(each, sol().config_diff, cases)
    for (old, new), ops in zip(cases, got):
        assert valid(old, new, [tuple(op) for op in ops]), (old, new, ops)


def make_input(n):
    rng = random.Random(n)
    pool = [f"key_{i}: value_{i % 7}" for i in range(60)]
    old = [rng.choice(pool) for _ in range(n)]
    new = [line if rng.random() < 0.7 else rng.choice(pool) for line in old]
    return old, new


def check_big(n, got):
    return valid(*make_input(n), [tuple(op) for op in got])


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
