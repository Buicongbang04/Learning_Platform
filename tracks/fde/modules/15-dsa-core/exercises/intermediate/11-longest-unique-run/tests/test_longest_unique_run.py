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


def brute(s):
    best = (0, 0)
    for start in range(len(s)):
        for end in range(start + 1, len(s) + 1):
            if len(set(s[start:end])) == end - start and end - start > best[1]:
                best = (start, end - start)
    return best


@pytest.mark.parametrize(("s", "want"), [
    pytest.param("", (0, 0), id="rong"),
    pytest.param("x", (0, 1), id="mot-ky-tu"),
    pytest.param("aaaa", (0, 1), id="toan-mot-ky-tu"),
    pytest.param("abcdef", (0, 6), id="khong-lap"),
    pytest.param("abcabcbb", (0, 3), id="hoa-chon-doan-dau"),
    pytest.param("pwwkew", (2, 3), id="vi-du-de-bai"),
    pytest.param("abba c", (2, 4), id="khoang-trang"),
    pytest.param("đăngđăng", (0, 4), id="chu-viet"),
    pytest.param("🔑🔒🔑🔓", (1, 3), id="emoji"),
])
def test_cases(s, want):
    assert fdedsa.call(sol().longest_unique_run, s) == want


def test_random_against_brute_force():
    rng = random.Random(1511)
    cases = [("".join(rng.choice("abcdé ") for _ in range(rng.randint(0, 20))),) for _ in range(300)]
    got = fdedsa.call(each, sol().longest_unique_run, cases)
    for (s,), answer in zip(cases, got):
        assert answer == brute(s), f"s={s!r}"


def make_input(n):
    return ("".join(chr(0x10000 + i) for i in range(n - 1)) + chr(0x10000),)


def test_perf():
    p = PERF["longest_unique_run"]
    fdedsa.check_perf(sol().longest_unique_run, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got == (0, p["n"] - 1))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["longest_unique_run"]
    fdedsa.expect_rejected(ex.module("naive.py").longest_unique_run, make_input, units=p["units"], n=p["n"])
