import random
import sys

import pytest
import yaml

import fdedsa
from testkit import Exercise, use_solution

ex = Exercise(__file__)
PERF = {p["func"]: p for p in yaml.safe_load((ex.dir / "README.md").read_text(encoding="utf-8").split("---\n")[1])["perf"]}
RECURSION_LIMIT = 1000


def sol():
    return ex.module("solution.py")


def refuse_recursion_limit(limit):
    raise RuntimeError("Bộ chấm khoá giới hạn đệ quy ở 1.000 tầng; không đổi được trong lúc chấm")


def lock_recursion():
    if sys.setrecursionlimit is not refuse_recursion_limit:
        sys.setrecursionlimit(RECURSION_LIMIT)
        sys.setrecursionlimit = refuse_recursion_limit


def runner(func, *args):
    lock_recursion()
    return func(*args)


def each(func, cases):
    lock_recursion()
    return [func(*case) for case in cases]
FUNC = "tokenize"


def segmentations(text, vocab):
    if not text:
        return [[]]
    return [[text[:k]] + rest for k in range(1, len(text) + 1) if text[:k] in vocab
            for rest in segmentations(text[k:], vocab)]


def brute(text, vocab):
    options = segmentations(text, set(vocab))
    if not options:
        return None
    fewest = min(map(len, options))
    return max((o for o in options if len(o) == fewest), key=lambda o: [len(t) for t in o])


def reference(text, vocab):
    words = set(vocab)
    longest = max(map(len, words), default=0)
    n = len(text)
    best = [None] * n + [0]
    for i in range(n - 1, -1, -1):
        for k in range(1, min(longest, n - i) + 1):
            if best[i + k] is not None and text[i:i + k] in words and (best[i] is None or best[i + k] + 1 < best[i]):
                best[i] = best[i + k] + 1
    if best[0] is None:
        return None
    out, i = [], 0
    while i < n:
        k = next(k for k in range(min(longest, n - i), 0, -1)
                 if best[i + k] is not None and best[i + k] == best[i] - 1 and text[i:i + k] in words)
        out.append(text[i:i + k])
        i += k
    return out


@pytest.mark.parametrize(("text", "vocab", "want"), [
    pytest.param("", ["a"], [], id="chuoi-rong"),
    pytest.param("abc", [], None, id="tu-dien-rong"),
    pytest.param("kubectlapply", ["kube", "ctl", "kubectl", "apply", "app", "ly"], ["kubectl", "apply"], id="vi-du-de-bai"),
    pytest.param("abcd", ["ab", "cd", "abc", "d"], ["abc", "d"], id="hoa-uu-tien-token-dau-dai"),
    pytest.param("aaaa", ["a", "aa"], ["aa", "aa"], id="it-token-nhat"),
    pytest.param("abx", ["a", "b"], None, id="khong-tach-duoc"),
    pytest.param("đăngnhập", ["đăng", "nhập", "đăngnh", "ập"], ["đăngnh", "ập"], id="unicode"),
])
def test_cases(text, vocab, want):
    assert fdedsa.call(runner, sol().tokenize, text, vocab) == want


def test_random_against_brute_force():
    rng = random.Random(1614)
    cases = []
    for _ in range(300):
        vocab = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(0, 6))})
        text = "".join(rng.choice("ab") for _ in range(rng.randint(0, 12)))
        cases.append((text, vocab))
    got = fdedsa.call(each, sol().tokenize, cases)
    for (text, vocab), answer in zip(cases, got):
        assert answer == brute(text, vocab), (text, vocab)


def make_input(n):
    rng = random.Random(n)
    vocab = list({"".join(rng.choice("abcd") for _ in range(rng.randint(3, 12))) for _ in range(3000)})
    parts, size = [], 0
    while size < n:
        parts.append(rng.choice(vocab))
        size += len(parts[-1])
    return "".join(parts), vocab


def check_big(n, got):
    return got == reference(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
