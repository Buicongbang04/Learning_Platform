import random
from collections.abc import Sequence

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}


class Ring(Sequence):
    def __init__(self, n, shift, values=None):
        self._n, self._shift, self._values, self._reads = n, shift, values, 0

    def __len__(self):
        return self._n

    def __getitem__(self, i):
        if not isinstance(i, int) or isinstance(i, bool):
            raise TypeError("ring chỉ cho đọc từng phần tử bằng chỉ số nguyên")
        if not 0 <= i < self._n:
            raise IndexError(f"ring[{i}] ngoài 0 … {self._n - 1}")
        self._reads += 1
        j = (i + self._shift) % self._n
        return self._values[j] if self._values is not None else 2 * j


def sol():
    return ex.module("solution.py")


def cap(n):
    return 3 * n.bit_length() + 3


def runner(find_in_ring, n, shift, target, values=None):
    ring = Ring(n, shift, values)
    return find_in_ring(ring, target), ring._reads


def runner_many(find_in_ring, cases):
    return [runner(find_in_ring, *case) for case in cases]


def rotated(values, shift):
    return values[shift:] + values[:shift]


BASE = [10, 20, 30, 40, 50]


@pytest.mark.parametrize(("values", "shift", "target"), [
    pytest.param([], 0, 5, id="rong"),
    pytest.param([7], 0, 7, id="mot-phan-tu-co"),
    pytest.param([7], 0, 8, id="mot-phan-tu-khong"),
    pytest.param(BASE, 0, 40, id="khong-xoay"),
    pytest.param(BASE, 1, 10, id="xoay-mot-buoc"),
    pytest.param(BASE, 4, 40, id="xoay-n-tru-1"),
    pytest.param(BASE, 3, 40, id="dich-o-diem-xoay"),
    pytest.param(BASE, 2, 5, id="nho-hon-moi-gia-tri"),
    pytest.param(BASE, 2, 55, id="lon-hon-moi-gia-tri"),
    pytest.param(BASE, 3, 35, id="giua-hai-gia-tri"),
    pytest.param([-30, -20, -10, 0, 15], 2, -20, id="so-am"),
])
def test_cases(values, shift, target):
    ring = rotated(values, shift)
    want = ring.index(target) if target in ring else -1
    got, reads = fdedsa.call(runner, sol().find_in_ring, len(values), shift, target, values)
    assert got == want, f"ring={ring}, target={target}: trả {got}"
    assert reads <= cap(len(values)), f"n={len(values)}: {reads} lần đọc, trần {cap(len(values))}"


def test_random_against_brute_force():
    rng = random.Random(1516)
    cases = []
    for _ in range(300):
        n = rng.choice([rng.randint(1, 12), rng.randint(1, 10**6)])
        shift = rng.randrange(n)
        target = rng.choice([2 * rng.randrange(n), 2 * rng.randrange(n) + 1, -1, 2 * n])
        cases.append((n, shift, target))
    got = fdedsa.call(runner_many, sol().find_in_ring, cases)
    for (n, shift, target), (answer, reads) in zip(cases, got):
        want = (target // 2 - shift) % n if target % 2 == 0 and 0 <= target < 2 * n else -1
        assert answer == want, f"n={n}, xoay {shift}, target={target}: trả {answer}"
        assert reads <= cap(n), f"n={n}: {reads} lần đọc, trần {cap(n)}"


def make_input(n):
    return n, n // 3, 2 * (n // 3 - 1)


def test_perf():
    p = PERF["find_in_ring"]
    n = p["n"]
    fdedsa.check_perf(runner, lambda n: (sol().find_in_ring, *make_input(n)), units=p["units"], n=n,
                      complexity=p["complexity"], verify=lambda got: got[0] == n - 1)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["find_in_ring"]
    fdedsa.expect_rejected(runner, lambda n: (ex.module("naive.py").find_in_ring, *make_input(n)),
                           units=p["units"], n=p["n"])
