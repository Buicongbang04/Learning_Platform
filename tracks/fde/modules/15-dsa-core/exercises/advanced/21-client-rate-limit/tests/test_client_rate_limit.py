import random
from collections import defaultdict, deque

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


def brute(log, limit, window):
    passed, blocked = [], []
    for i, (ts, client) in enumerate(log):
        if sum(1 for t, c in passed if c == client and ts - window < t <= ts) < limit:
            passed.append((ts, client))
        else:
            blocked.append(i)
    return blocked


def reference(log, limit, window):
    passed, blocked = defaultdict(deque), []
    for i, (ts, client) in enumerate(log):
        recent = passed[client]
        while recent and recent[0] <= ts - window:
            recent.popleft()
        if len(recent) < limit:
            recent.append(ts)
        else:
            blocked.append(i)
    return blocked


K = "key-a"


@pytest.mark.parametrize(("log", "limit", "window", "want"), [
    pytest.param([], 3, 10, [], id="log-rong"),
    pytest.param([(0, K), (1, K), (5, K), (10, K), (11, K)], 2, 10, [2], id="vi-du-de-bai"),
    pytest.param([(0, K), (0, K), (1, K)], 1, 5, [1, 2], id="limit-1"),
    pytest.param([(3, K), (3, K), (3, K)], 2, 1, [2], id="cung-ts"),
    pytest.param([(0, K), (10, K)], 1, 10, [], id="ranh-gioi-bang-window"),
    pytest.param([(0, K), (9, K), (10, K)], 1, 10, [1], id="bi-chan-khong-tinh"),
    pytest.param([(0, "a"), (0, "b"), (1, "a"), (1, "b")], 1, 5, [2, 3], id="client-doc-lap"),
    pytest.param([(0, "khoá-ü"), (1, "khoá-ü"), (1, "khoa-u")], 1, 5, [1], id="client-unicode"),
])
def test_cases(log, limit, window, want):
    assert fdedsa.call(sol().throttled, log, limit, window) == want


@pytest.mark.parametrize(("limit", "window"), [(0, 10), (3, 0)])
def test_invalid_arguments(limit, window):
    with pytest.raises(ValueError):
        fdedsa.call(sol().throttled, [(0, K)], limit, window)


def test_random_against_brute_force():
    rng = random.Random(1521)
    cases = []
    for _ in range(300):
        ts, log = 0, []
        for _ in range(rng.randint(0, 30)):
            ts += rng.choice([0, 0, 1, 2, 5])
            log.append((ts, rng.choice("abc")))
        cases.append((log, rng.randint(1, 4), rng.randint(1, 8)))
    got = fdedsa.call(each, sol().throttled, cases)
    for (log, limit, window), answer in zip(cases, got):
        assert answer == brute(log, limit, window), f"log={log}, limit={limit}, window={window}"


def make_input(n):
    rng = random.Random(n)
    log = [(i, "hot" if rng.random() < 0.5 else f"client-{rng.randrange(19)}") for i in range(n)]
    return log, 5000, 25000


def test_perf():
    p = PERF["throttled"]
    want = reference(*make_input(p["n"]))
    fdedsa.check_perf(sol().throttled, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["throttled"]
    fdedsa.expect_rejected(ex.module("naive.py").throttled, make_input, units=p["units"], n=p["n"])
