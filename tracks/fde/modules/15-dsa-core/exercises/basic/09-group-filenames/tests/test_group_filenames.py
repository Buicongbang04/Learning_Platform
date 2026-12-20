import random
import unicodedata
from collections import Counter

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
COMPOSED = "\u00e9"
DECOMPOSED = "e\u0301"


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def brute(names):
    groups = []
    for name in names:
        bag = Counter(unicodedata.normalize("NFC", name))
        home = next((g for g in groups if Counter(unicodedata.normalize("NFC", g[0])) == bag), None)
        if home is None:
            groups.append([name])
        else:
            home.append(name)
    return groups


@pytest.mark.parametrize(("names", "want"), [
    pytest.param([], [], id="rong"),
    pytest.param(["a.log"], [["a.log"]], id="mot-ten"),
    pytest.param(["", "x", ""], [["", ""], ["x"]], id="ten-rong"),
    pytest.param(["ab", "ab", "ba"], [["ab", "ab", "ba"]], id="trung-ten"),
    pytest.param(["log", "Log", "gol"], [["log", "gol"], ["Log"]], id="phan-biet-hoa-thuong"),
    pytest.param([f"caf{COMPOSED}", f"{DECOMPOSED}fac"], [[f"caf{COMPOSED}", f"{DECOMPOSED}fac"]], id="unicode-nfc"),
    pytest.param(["bao-cao.txt", "txt.oacob-a", "log", "gol", "Log"],
                 [["bao-cao.txt", "txt.oacob-a"], ["log", "gol"], ["Log"]], id="vi-du-de-bai"),
    pytest.param(["z", "y", "x", "z"], [["z", "z"], ["y"], ["x"]], id="thu-tu-nhom"),
])
def test_cases(names, want):
    assert fdedsa.call(sol().group_names, names) == want


def test_random_against_brute_force():
    rng = random.Random(1509)
    letters = ["a", "b", "c", "A", COMPOSED, DECOMPOSED]
    cases = [(["".join(rng.choice(letters) for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(0, 12))],)
             for _ in range(300)]
    got = fdedsa.call(each, sol().group_names, cases)
    for (names,), answer in zip(cases, got):
        assert answer == brute(names), f"names={names}"


def make_input(n):
    rng = random.Random(n)
    return ([f"{rng.randrange(10**12):012d}" for _ in range(n)],)


def test_perf():
    p = PERF["group_names"]
    fdedsa.check_perf(sol().group_names, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: sum(map(len, got)) == p["n"])


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["group_names"]
    fdedsa.expect_rejected(ex.module("naive.py").group_names, make_input, units=p["units"], n=p["n"])
