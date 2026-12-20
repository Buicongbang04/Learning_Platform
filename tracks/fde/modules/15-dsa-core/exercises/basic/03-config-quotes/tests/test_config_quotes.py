import random

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
OPEN = {")": "(", "]": "[", "}": "{"}


def sol():
    return ex.module("solution.py")


def each(func, cases):
    return [func(*case) for case in cases]


def reference(line):
    depth = []
    i, quote = 0, ""
    while i < len(line):
        ch = line[i]
        if ch == "\\":
            if i + 1 == len(line):
                return False
            i += 2
            continue
        if quote:
            quote = "" if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch in "([{":
            depth.append(ch)
        elif ch in OPEN and (not depth or depth.pop() != OPEN[ch]):
            return False
        i += 1
    return not depth and not quote


@pytest.mark.parametrize(("line", "want"), [
    pytest.param("", True, id="rong"),
    pytest.param("port=8080", True, id="chi-chu"),
    pytest.param("hosts=[a, (b, {c})]", True, id="ngoac-long"),
    pytest.param("{a: (b]}", False, id="sai-loai"),
    pytest.param("x)(", False, id="dong-truoc-mo"),
    pytest.param("[a, (b]", False, id="thieu-dong"),
    pytest.param('url="http://x/(a"', True, id="ngoac-trong-chuoi"),
    pytest.param("""msg="it's" """, True, id="nhay-don-trong-nhay-kep"),
    pytest.param("""msg='say "hi"'""", True, id="nhay-kep-trong-nhay-don"),
    pytest.param("name='it\\'s'", True, id="thoat-trong-chuoi"),
    pytest.param("a=\\(", True, id="thoat-ngoai-chuoi"),
    pytest.param("path=C:\\", False, id="thoat-cuoi-dong"),
    pytest.param('token="abc', False, id="chuoi-chua-dong"),
    pytest.param('[a, "b]"', False, id="ngoac-dong-nam-trong-chuoi"),
    pytest.param("tên=（giá trị）", True, id="unicode-ngoac-toan-kho"),
    pytest.param("k=[\"ä\", 'ö', {\"ü\": (1)}]", True, id="unicode-trong-chuoi"),
])
def test_cases(line, want):
    assert fdedsa.call(sol().balanced, line) is want


def test_random_against_brute_force():
    rng = random.Random(1503)
    alphabet = "()[]{}'\"\\ab é"
    cases = [("".join(rng.choice(alphabet) for _ in range(rng.randint(0, 14))),) for _ in range(400)]
    got = fdedsa.call(each, sol().balanced, cases)
    for (line,), answer in zip(cases, got):
        assert answer is reference(line), f"line={line!r}"


def make_input(n):
    depth = n // 2 - 2
    opens = "".join("([{"[i % 3] for i in range(depth))
    closes = "".join(")]}"[i % 3] for i in reversed(range(depth)))
    return (opens + '"x' + closes[:1] + '"' + closes,)


def test_perf():
    p = PERF["balanced"]
    fdedsa.check_perf(sol().balanced, make_input, units=p["units"], n=p["n"], complexity=p["complexity"],
                      verify=lambda got: got is True)


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF["balanced"]
    fdedsa.expect_rejected(ex.module("naive.py").balanced, make_input, units=p["units"], n=p["n"])
