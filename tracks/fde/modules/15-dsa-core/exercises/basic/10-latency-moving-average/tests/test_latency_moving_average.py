import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
WINDOW = 5000


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def close(got, want):
    return len(got) == len(want) and all(g == pytest.approx(w, rel=1e-9, abs=1e-6) for g, w in zip(got, want))


def brute(latencies, k):
    return [sum(latencies[i:i + k]) / k for i in range(len(latencies) - k + 1)]


@pytest.mark.parametrize(("latencies", "k", "want"), [
    pytest.param([], 1, [], id="rong"),
    pytest.param([3, 9], 1, [3.0, 9.0], id="k-bang-1"),
    pytest.param([10, 20, 30, 40], 2, [15.0, 25.0, 35.0], id="vi-du-de-bai"),
    pytest.param([10, 20, 30], 3, [20.0], id="k-bang-do-dai"),
    pytest.param([10, 20], 3, [], id="k-lon-hon-do-dai"),
    pytest.param([0.1, 0.2, 0.3, 0.4], 3, [0.2, 0.3], id="so-thuc"),
    pytest.param([0, 0, 0], 2, [0.0, 0.0], id="toan-0"),
])
def test_cases(latencies, k, want):
    assert close(fdedsa.call(sol().moving_average, latencies, k), want)


@pytest.mark.parametrize("k", [0, -3])
def test_invalid_window(k):
    with pytest.raises(ValueError):
        fdedsa.call(sol().moving_average, [1, 2, 3], k)


def test_random_against_brute_force():
    rng = random.Random(1510)
    cases = []
    for _ in range(300):
        latencies = [rng.choice([rng.randint(0, 900), rng.uniform(0, 900)]) for _ in range(rng.randint(0, 30))]
        cases.append((latencies, rng.randint(1, 32)))
    got = fdedsa.call(each, sol().moving_average, cases)
    for (latencies, k), answer in zip(cases, got):
        assert close(answer, brute(latencies, k)), f"latencies={latencies}, k={k}"


def make_input(n):
    rng = random.Random(n)
    return [rng.randint(5, 2000) for _ in range(n)], WINDOW


def test_perf():
    p = PERF["moving_average"]
    latencies, _ = make_input(p["n"])
    tail = sum(latencies[-WINDOW:]) / WINDOW
    fdedsa.check_perf(sol().moving_average, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: len(got) == p["n"] - WINDOW + 1 and got[-1] == pytest.approx(tail))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["moving_average"]
    fdedsa.expect_rejected(ex.module("naive.py").moving_average, make_input, units=p["units"], n=p["n"])
