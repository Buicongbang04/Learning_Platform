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


def brute(names):
    out = []
    for name in names:
        name = name.strip()
        if name and all(name.rstrip(".").lower() != kept.rstrip(".").lower() for kept in out):
            out.append(name)
    return out


@pytest.mark.parametrize(("names", "want"), [
    pytest.param([], [], id="rong"),
    pytest.param(["web01"], ["web01"], id="mot-ten"),
    pytest.param(["web01", "WEB01", "Web01"], ["web01"], id="chu-hoa"),
    pytest.param(["db01.corp.", "db01.corp", "db01.corp.."], ["db01.corp."], id="dau-cham-cuoi"),
    pytest.param(["  app ", "app"], ["app"], id="khoang-trang"),
    pytest.param(["   ", "", "x"], ["x"], id="ten-rong"),
    pytest.param(["MÁY-Ă", "máy-ă", "may-a"], ["MÁY-Ă", "may-a"], id="unicode"),
    pytest.param([" web01 ", "DB01.corp.", "Web01", "db01.corp", ""], ["web01", "DB01.corp."], id="vi-du-de-bai"),
    pytest.param(["b", "a", "b", "c", "a"], ["b", "a", "c"], id="giu-thu-tu"),
])
def test_cases(names, want):
    assert fdedsa.call(sol().dedupe_hosts, names) == want


def test_random_against_brute_force():
    rng = random.Random(1504)
    pool = ["web01", "WEB01", "web01.", " db ", "DB.", "Máy", "MÁY", "", "  ", "a.b", "A.B.."]
    cases = [([rng.choice(pool) for _ in range(rng.randint(0, 12))],) for _ in range(300)]
    got = fdedsa.call(each, sol().dedupe_hosts, cases)
    for (names,), answer in zip(cases, got):
        assert answer == brute(names), f"names={names}"


def make_input(n):
    return ([f"node-{i:06d}.dc{i % 7}.corp" for i in range(n - 1)] + ["NODE-000000.DC0.CORP."],)


def test_perf():
    p = PERF["dedupe_hosts"]
    fdedsa.check_perf(sol().dedupe_hosts, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: len(got) == p["n"] - 1)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["dedupe_hosts"]
    fdedsa.expect_rejected(ex.module("naive.py").dedupe_hosts, make_input, units=p["units"], n=p["n"])
