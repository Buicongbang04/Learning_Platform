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
FUNC = "merge_streams"
STREAMS = 2000


def reference(streams):
    tagged = [(ts, i, j, line) for i, stream in enumerate(streams) for j, (ts, line) in enumerate(stream)]
    return [(ts, line) for ts, _i, _j, line in sorted(tagged)]


@pytest.mark.parametrize(("streams", "want"), [
    pytest.param([], [], id="khong-luong"),
    pytest.param([[], []], [], id="luong-rong"),
    pytest.param([[(1, "a1"), (5, "a5")]], [(1, "a1"), (5, "a5")], id="mot-luong"),
    pytest.param([[(1, "a1"), (4, "a4")], [(2, "b2")], [(3, "c3"), (9, "c9")]],
                 [(1, "a1"), (2, "b2"), (3, "c3"), (4, "a4"), (9, "c9")], id="vi-du-de-bai"),
    pytest.param([[(5, "a")], [(5, "b")], [(5, "c")]], [(5, "a"), (5, "b"), (5, "c")], id="hoa-theo-chi-so-luong"),
    pytest.param([[(2, "x"), (2, "y")], [(2, "z")]], [(2, "x"), (2, "y"), (2, "z")], id="hoa-trong-mot-luong"),
    pytest.param([[(-3, "trước mốc")], [(0, "mốc")]], [(-3, "trước mốc"), (0, "mốc")], id="am-va-unicode"),
])
def test_cases(streams, want):
    assert [tuple(x) for x in fdedsa.call(runner, sol().merge_streams, streams)] == want


def test_random_against_brute_force():
    rng = random.Random(1612)
    cases = []
    for _ in range(300):
        streams = [sorted((rng.randint(0, 9), f"s{i}") for _ in range(rng.randint(0, 6))) for i in range(rng.randint(0, 6))]
        cases.append((streams,))
    got = fdedsa.call(each, sol().merge_streams, cases)
    for (streams,), answer in zip(cases, got):
        assert [tuple(x) for x in answer] == reference(streams), streams


def make_input(n):
    rng = random.Random(n)
    streams = [[] for _ in range(STREAMS)]
    for t in range(n):
        streams[rng.randrange(STREAMS)].append((t // 3, f"l{t}"))
    return (streams,)


def check_big(n, got):
    return len(got) == n and [tuple(x) for x in got[:: n // 500]] == reference(*make_input(n))[:: n // 500]


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
