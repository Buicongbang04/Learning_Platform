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


def brute(windows):
    marked = sorted({minute for s, e in windows for minute in range(s, e)})
    out = []
    for minute in marked:
        if out and out[-1][1] == minute:
            out[-1] = (out[-1][0], minute + 1)
        else:
            out.append((minute, minute + 1))
    return out


@pytest.mark.parametrize(("windows", "want"), [
    pytest.param([], [], id="rong"),
    pytest.param([(5, 9)], [(5, 9)], id="mot-cua-so"),
    pytest.param([(0, 30), (30, 45)], [(0, 45)], id="cham-nhau"),
    pytest.param([(0, 100), (10, 20)], [(0, 100)], id="long-nhau"),
    pytest.param([(3, 7), (3, 7)], [(3, 7)], id="trung-het"),
    pytest.param([(0, 10), (11, 20)], [(0, 10), (11, 20)], id="roi-nhau"),
    pytest.param([(60, 90), (0, 30), (30, 45), (80, 120)], [(0, 45), (60, 120)], id="vi-du-de-bai"),
    pytest.param([(-30, -10), (-15, 5)], [(-30, 5)], id="so-am"),
])
def test_cases(windows, want):
    assert fdedsa.call(sol().merge_windows, windows) == want


@pytest.mark.parametrize("bad", [(5, 5), (9, 2)])
def test_invalid_window(bad):
    with pytest.raises(ValueError):
        fdedsa.call(sol().merge_windows, [(0, 3), bad])


def test_random_against_brute_force():
    rng = random.Random(1513)
    cases = []
    for _ in range(300):
        windows = []
        for _ in range(rng.randint(0, 10)):
            start = rng.randint(-20, 40)
            windows.append((start, start + rng.randint(1, 12)))
        cases.append((windows,))
    got = fdedsa.call(each, sol().merge_windows, cases)
    for (windows,), answer in zip(cases, got):
        assert answer == brute(windows), f"windows={windows}"


def make_input(n):
    rng = random.Random(n)
    windows = [(10 * i, 10 * i + 5) for i in range(n - 1)] + [(-3, 2)]
    rng.shuffle(windows)
    return (windows,)


def test_perf():
    p = PERF["merge_windows"]
    fdedsa.check_perf(sol().merge_windows, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: len(got) == p["n"] - 1 and got[0] == (-3, 5))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["merge_windows"]
    fdedsa.expect_rejected(ex.module("naive.py").merge_windows, make_input, units=p["units"], n=p["n"])
