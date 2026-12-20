import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


def sol():
    return ex.module("solution.py")


def cap(n):
    return 0 if n == 0 else (n - 1).bit_length() + 1


def runner(first_broken, n, bad):
    def is_broken(i):
        if not 0 <= i < n:
            raise IndexError(f"is_broken({i}) ngoài 0 … {n - 1}")
        return i >= bad

    counter = fdedsa.CallCounter(is_broken)
    return first_broken(n, counter), counter.calls


def runner_many(first_broken, cases):
    return [runner(first_broken, n, bad) for n, bad in cases]


def expected(n, bad):
    return bad if bad < n else -1


@pytest.mark.parametrize(("n", "bad"), [
    pytest.param(0, 0, id="n-0"),
    pytest.param(1, 0, id="n-1-hong"),
    pytest.param(1, 1, id="n-1-tot"),
    pytest.param(2, 1, id="n-2-ban-cuoi"),
    pytest.param(8, 0, id="hong-tu-dau"),
    pytest.param(8, 5, id="vi-du-de-bai"),
    pytest.param(8, 7, id="chi-ban-cuoi"),
    pytest.param(8, 8, id="khong-hong"),
    pytest.param(1000, 512, id="khong-phai-luy-thua-2"),
    pytest.param(2**20, 2**20 - 1, id="luy-thua-2"),
    pytest.param(999_999, 999_999, id="lon-khong-hong"),
])
def test_cases(n, bad):
    got, calls = fdedsa.call(runner, sol().first_broken, n, bad)
    assert got == expected(n, bad), f"n={n}, hỏng từ {bad}: trả {got}"
    assert calls <= cap(n), f"n={n}: {calls} lời gọi, trần ⌈log₂ n⌉ + 1 = {cap(n)}"


def test_random_against_brute_force():
    rng = random.Random(1505)
    cases = []
    for _ in range(300):
        n = rng.choice([rng.randint(0, 20), rng.randint(0, 10**6)])
        cases.append((n, rng.randint(0, n)))
    got = fdedsa.call(runner_many, sol().first_broken, cases)
    for (n, bad), (answer, calls) in zip(cases, got):
        assert answer == expected(n, bad), f"n={n}, hỏng từ {bad}: trả {answer}"
        assert calls <= cap(n), f"n={n}, hỏng từ {bad}: {calls} lời gọi, trần {cap(n)}"


def make_input(n):
    return n, n - 3


def test_perf():
    p = PERF["first_broken"]
    fdedsa.check_perf(runner, lambda n: (sol().first_broken, *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: got[0] == p["n"] - 3)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["first_broken"]
    fdedsa.expect_rejected(runner, lambda n: (ex.module("naive.py").first_broken, *make_input(n)),
                           units=p["units"], n=p["n"])
