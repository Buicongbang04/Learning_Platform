import random
from collections import Counter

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


def brute_top(lines, k):
    ips = [line.split()[0] for line in lines if line.strip()]
    return sorted(((ip, ips.count(ip)) for ip in set(ips)), key=lambda item: (-item[1], item[0]))[:max(k, 0)]


def brute_unique(codes):
    return next((i for i, code in enumerate(codes) if codes.count(code) == 1), -1)


def brute_close(timestamps, gap):
    return any(abs(a - b) <= gap for i, a in enumerate(timestamps) for b in timestamps[i + 1:])


LINES = ["10.0.0.2 GET /", "10.0.0.1 GET /a", "10.0.0.2 POST /b"]


@pytest.mark.parametrize(("lines", "k", "want"), [
    pytest.param([], 3, [], id="rong"),
    pytest.param(LINES, 1, [("10.0.0.2", 2)], id="vi-du-de-bai"),
    pytest.param(LINES, 5, [("10.0.0.2", 2), ("10.0.0.1", 1)], id="it-hon-k"),
    pytest.param(LINES, 0, [], id="k-0"),
    pytest.param(["b x", "a y", "c z"], 2, [("a", 1), ("b", 1)], id="hoa-theo-ip"),
    pytest.param(["", "   ", "1.1.1.1 GET"], 2, [("1.1.1.1", 1)], id="dong-rong"),
    pytest.param(["máy-α GET", "máy-α PUT", "fe80::1 GET"], 2, [("máy-α", 2), ("fe80::1", 1)], id="unicode"),
])
def test_top_talkers_cases(lines, k, want):
    assert [tuple(x) for x in fdedsa.call(sol().top_talkers, lines, k)] == want


@pytest.mark.parametrize(("codes", "want"), [
    pytest.param([], -1, id="rong"),
    pytest.param(["E1"], 0, id="mot-phan-tu"),
    pytest.param(["E42", "E17", "E42", "E99"], 1, id="vi-du-de-bai"),
    pytest.param(["E1", "E1", "E2", "E2"], -1, id="khong-co"),
    pytest.param(["e1", "E1", "e1"], 1, id="phan-biet-hoa-thuong"),
    pytest.param(["lỗi", "lỗi", "错误"], 2, id="unicode"),
])
def test_first_unique_code_cases(codes, want):
    assert fdedsa.call(sol().first_unique_code, codes) == want


@pytest.mark.parametrize(("timestamps", "gap", "want"), [
    pytest.param([], 10, False, id="rong"),
    pytest.param([5], 10, False, id="mot-phan-tu"),
    pytest.param([300, 0, 125], 120, False, id="vi-du-de-bai"),
    pytest.param([300, 0, 125], 175, True, id="vi-du-gap-lon"),
    pytest.param([7, 7], 0, True, id="trung-gap-0"),
    pytest.param([0, 10], 10, True, id="dung-bang-gap"),
    pytest.param([-50, 40, -5], 44, False, id="so-am"),
])
def test_has_close_pair_cases(timestamps, gap, want):
    assert fdedsa.call(sol().has_close_pair, timestamps, gap) is want


def test_has_close_pair_negative_gap():
    with pytest.raises(ValueError):
        fdedsa.call(sol().has_close_pair, [1, 2], -1)


def test_top_talkers_random_against_brute_force():
    rng = random.Random(1525)
    cases = [([f"10.0.0.{rng.randint(1, 6)} GET /{j}" if rng.random() < 0.9 else " " for j in range(rng.randint(0, 25))],
              rng.randint(-1, 7)) for _ in range(300)]
    got = fdedsa.call(each, sol().top_talkers, cases)
    for (lines, k), answer in zip(cases, got):
        assert [tuple(x) for x in answer] == brute_top(lines, k), f"lines={lines}, k={k}"


def test_first_unique_code_random_against_brute_force():
    rng = random.Random(2525)
    cases = [([rng.choice(["E1", "E2", "E3", "e1", "W9", "Ê"]) for _ in range(rng.randint(0, 12))],) for _ in range(300)]
    got = fdedsa.call(each, sol().first_unique_code, cases)
    for (codes,), answer in zip(cases, got):
        assert answer == brute_unique(codes), f"codes={codes}"


def test_has_close_pair_random_against_brute_force():
    rng = random.Random(3525)
    cases = [([rng.randint(-100, 100) for _ in range(rng.randint(0, 12))], rng.randint(0, 15)) for _ in range(300)]
    got = fdedsa.call(each, sol().has_close_pair, cases)
    for (timestamps, gap), answer in zip(cases, got):
        assert answer is brute_close(timestamps, gap), f"timestamps={timestamps}, gap={gap}"


def make_top(n):
    rng = random.Random(n)
    ips = [f"10.0.{j // 250}.{j % 250}" for j in (rng.randrange(n // 10) for _ in range(n))]
    return [f"{ip} GET /api/{i}" for i, ip in enumerate(ips)], 10


def make_unique(n):
    return [f"E{i % 1000:03d}" for i in range(n - 1)] + ["E-RARE"],


def make_close(n):
    rng = random.Random(n)
    stamps = [60 * i for i in range(n)]
    rng.shuffle(stamps)
    return stamps, 59


INPUTS = {"top_talkers": make_top, "first_unique_code": make_unique, "has_close_pair": make_close}


def expected(func, n):
    if func == "top_talkers":
        lines, k = make_top(n)
        counts = Counter(line.split()[0] for line in lines)
        return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:k]
    return {"first_unique_code": n - 1, "has_close_pair": False}[func]


@pytest.mark.parametrize("func", list(INPUTS))
def test_perf(func):
    p = PERF[func]
    want = expected(func, p["n"])
    fdedsa.check_perf(getattr(sol(), func), INPUTS[func], units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: (list(map(tuple, got)) if func == "top_talkers" else got) == want)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
@pytest.mark.parametrize("func", list(INPUTS))
def test_perf_naive_rejected(func):
    p = PERF[func]
    fdedsa.expect_rejected(getattr(ex.module("naive.py"), func), INPUTS[func], units=p["units"], n=p["n"])
