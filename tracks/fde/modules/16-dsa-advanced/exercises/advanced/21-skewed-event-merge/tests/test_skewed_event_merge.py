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
FUNC = "merge_events"


def reference(sources, window):
    tagged = sorted((ts + offset, s, i, event_id, name)
                    for s, (name, offset, events) in enumerate(sources) for i, (ts, event_id) in enumerate(events))
    last, out = {}, []
    for ts, _s, _i, event_id, name in tagged:
        if event_id in last and ts - last[event_id] <= window:
            continue
        last[event_id] = ts
        out.append((ts, event_id, name))
    return out


A = ("gateway", 0, [(100, "e1"), (130, "e2")])
B = ("worker", -20, [(115, "e1"), (300, "e3")])


@pytest.mark.parametrize(("sources", "window"), [
    pytest.param([], 10, id="khong-nguon"),
    pytest.param([("x", 5, [])], 10, id="nguon-rong"),
    pytest.param([A, B], 10, id="vi-du-de-bai"),
    pytest.param([("a", 0, [(0, "e"), (10, "e"), (21, "e")])], 10, id="cua-so-tinh-tu-ban-giu-lai"),
    pytest.param([("a", 0, [(5, "e")]), ("b", 0, [(5, "e")])], 0, id="hoa-theo-chi-so-nguon"),
    pytest.param([("a", 3600, [(0, "e")]), ("b", 0, [(0, "f"), (3600, "e")])], 0, id="lech-mot-gio"),
    pytest.param([("máy-chủ-1", -2, [(10, "sự-kiện")]), ("máy-chủ-2", 0, [(9, "sự-kiện")])], 5, id="unicode"),
])
def test_cases(sources, window):
    assert [tuple(x) for x in fdedsa.call(runner, sol().merge_events, sources, window)] == reference(sources, window)


def test_negative_window():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().merge_events, [], -1)


def test_random_against_brute_force():
    rng = random.Random(1621)
    cases = []
    for _ in range(300):
        sources = [(f"s{k}", rng.randint(-30, 30), sorted((rng.randint(0, 100), f"e{rng.randint(1, 6)}")
                                                          for _ in range(rng.randint(0, 8)))) for k in range(rng.randint(0, 4))]
        cases.append((sources, rng.randint(0, 40)))
    got = fdedsa.call(each, sol().merge_events, cases)
    for (sources, window), answer in zip(cases, got):
        assert [tuple(x) for x in answer] == reference(sources, window), (sources, window)


def make_input(n):
    rng = random.Random(n)
    sources = []
    for k in range(5):
        events = sorted((rng.randrange(86400), f"evt-{rng.randrange(n // 2):07d}") for _ in range(n // 5))
        sources.append((f"node-{k}", rng.randint(-120, 120), events))
    return sources, 3600


def check_big(n, got):
    return [tuple(x) for x in got] == reference(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
