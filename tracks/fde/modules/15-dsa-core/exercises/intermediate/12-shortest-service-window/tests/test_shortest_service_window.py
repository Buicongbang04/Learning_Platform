import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
SPREAD = 50


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def brute(events, required):
    best = None
    for start in range(len(events)):
        for end in range(start, len(events)):
            if required <= set(events[start:end + 1]):
                if best is None or end - start < best[1] - best[0]:
                    best = (start, end)
                break
    return best


@pytest.mark.parametrize(("events", "required", "want"), [
    pytest.param([], {"api"}, None, id="rong"),
    pytest.param(["api", "db"], {"api", "cache"}, None, id="thieu-service"),
    pytest.param(["db", "api", "db"], {"api"}, (1, 1), id="mot-service"),
    pytest.param(["api", "db", "cache"], {"api", "cache"}, (0, 2), id="ca-day"),
    pytest.param(["api", "db", "api", "cache", "db"], {"db", "cache"}, (3, 4), id="vi-du-de-bai"),
    pytest.param(["a", "b", "x", "a", "b"], {"a", "b"}, (0, 1), id="hoa-chon-doan-dau"),
    pytest.param(["a", "a", "a", "b", "a"], {"a", "b"}, (2, 3), id="lap-trong-doan"),
    pytest.param(["máy-chủ", "dịch-vụ", "khác", "máy-chủ"], {"dịch-vụ", "máy-chủ"}, (0, 1), id="unicode"),
])
def test_cases(events, required, want):
    assert fdedsa.call(sol().shortest_cover, events, required) == want


def test_empty_required():
    with pytest.raises(ValueError):
        fdedsa.call(sol().shortest_cover, ["api"], set())


def test_random_against_brute_force():
    rng = random.Random(1512)
    cases = []
    for _ in range(300):
        events = [rng.choice("abcdx") for _ in range(rng.randint(0, 25))]
        cases.append((events, set(rng.sample("abcd", rng.randint(1, 3)))))
    got = fdedsa.call(each, sol().shortest_cover, cases)
    for (events, required), answer in zip(cases, got):
        assert answer == brute(events, required), f"events={events}, required={required}"


def make_input(n):
    rng = random.Random(n)
    events = [f"noise-{rng.randrange(300)}" for _ in range(n)]
    gap = n // SPREAD
    for k in range(SPREAD):
        events[k * gap + 1] = f"need-{k}"
    return events, {f"need-{k}" for k in range(SPREAD)}


def test_perf():
    p = PERF["shortest_cover"]
    gap = p["n"] // SPREAD
    fdedsa.check_perf(sol().shortest_cover, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == (1, (SPREAD - 1) * gap + 1))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["shortest_cover"]
    fdedsa.expect_rejected(ex.module("naive.py").shortest_cover, make_input, units=p["units"], n=p["n"])
