import datetime
import json
import os
import random
import re
import sys
import time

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


def in_hanoi():
    os.environ["TZ"] = "Asia/Ho_Chi_Minh"
    time.tzset()


def runner(func, *args):
    in_hanoi()
    lock_recursion()
    return func(*args)


def each(func, cases):
    in_hanoi()
    lock_recursion()
    return [func(*case) for case in cases]
FUNC = "sessions"
BASE = 1_766_188_800


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def reference(lines, gap):
    events, bad = {}, 0
    for line in lines:
        if not line.strip():
            continue
        user, ts = None, None
        try:
            if line.lstrip().startswith("{"):
                data = json.loads(line)
                if isinstance(data, dict) and type(data.get("ts")) is int and isinstance(data.get("user"), str):
                    user, ts = data["user"], data["ts"]
            else:
                head, *pairs = line.split()
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", head):
                    raise ValueError(head)
                stamp = datetime.datetime.strptime(head, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.UTC)
                fields = dict(p.split("=", 1) for p in pairs if "=" in p)
                user, ts = fields.get("user"), int(stamp.timestamp())
        except ValueError:
            pass
        if not user:
            bad += 1
            continue
        events.setdefault(user, []).append(ts)
    out = []
    for user in sorted(events):
        times = sorted(events[user])
        start = prev = times[0]
        count = 0
        for t in times:
            if t - prev > gap:
                out.append((user, start, prev, count))
                start, count = t, 0
            prev, count = t, count + 1
        out.append((user, start, prev, count))
    return out, bad


def kv(ts, user, action="x"):
    return f"{iso(ts)} user={user} action={action}"


def js(ts, user):
    return '{"ts": %d, "user": "%s", "msg": "ok"}' % (ts, user)


SAMPLE = [kv(BASE, "alice", "login"), js(BASE + 100, "alice"), kv(BASE + 1000, "alice"), js(BASE + 50, "bob"),
          "garbage line", '{"ts": "soon", "user": "bob"}', "", kv(BASE + 1600, "alice")]


@pytest.mark.parametrize(("lines", "gap"), [
    pytest.param([], 600, id="rong"),
    pytest.param(SAMPLE, 600, id="vi-du-de-bai"),
    pytest.param([kv(BASE, "a"), kv(BASE + 600, "a")], 600, id="khoang-lang-dung-bang-gap"),
    pytest.param([kv(BASE, "a"), kv(BASE + 601, "a")], 600, id="khoang-lang-qua-gap"),
    pytest.param([kv(BASE + 9, "a"), kv(BASE, "a"), kv(BASE + 9, "a")], 0, id="khong-theo-thu-tu-va-trung"),
    pytest.param(["2026-13-40T99:00:00Z user=a", "2026-12-20T10:00:00Z action=x", '{"ts": true, "user": "a"}',
                  '{"ts": 5, "user": ""}', "[1, 2]", "   ", "2026-12-20 user=a", "20261220T100000Z user=a",
                  "2026-12-20T10:00:00+07:00 user=a", "2026-12-20T10:00:00 user=a", "2026-12-20T10:00:00Z user=",
                  kv(BASE, "ok")], 60, id="dong-hong"),
    pytest.param([kv(BASE, "người-dùng-ă"), js(BASE + 5, "người-dùng-ă")], 60, id="unicode"),
])
def test_cases(lines, gap):
    got = fdedsa.call(runner, sol().sessions, lines, gap)
    assert ([tuple(s) for s in got[0]], got[1]) == reference(lines, gap)


def test_negative_gap():
    with pytest.raises(ValueError):
        fdedsa.call(runner, sol().sessions, [], -1)


def test_random_against_brute_force():
    rng = random.Random(1620)
    cases = []
    for _ in range(200):
        lines = []
        for _ in range(rng.randint(0, 25)):
            ts, user = BASE + rng.randint(0, 3000), rng.choice(["an", "bình", "chi"])
            lines.append(rng.choice([kv(ts, user), js(ts, user), "???", '{"user": "an"}']))
        cases.append((lines, rng.randint(0, 900)))
    got = fdedsa.call(each, sol().sessions, cases)
    for (lines, gap), (found, bad) in zip(cases, got):
        assert ([tuple(s) for s in found], bad) == reference(lines, gap)


def make_input(n):
    rng = random.Random(n)
    lines = []
    for i in range(n):
        ts, user = BASE + rng.randrange(3 * 86400), f"user-{rng.randrange(500):04d}"
        lines.append("broken" if i % 50 == 0 else kv(ts, user) if i % 2 else js(ts, user))
    return lines, 600


def check_big(n, got):
    found, bad = got
    return ([tuple(s) for s in found], bad) == reference(*make_input(n))


def test_perf():
    p = PERF[FUNC]
    fdedsa.check_perf(runner, lambda n: (getattr(sol(), FUNC), *make_input(n)), units=p["units"], n=p["n"],
                      complexity=p["complexity"], verify=lambda got: check_big(p["n"], got))


@pytest.mark.skipif(not use_solution(), reason="Đối chứng của bộ chấm, chỉ chạy với SOLUTION=1")
def test_perf_naive_rejected():
    p = PERF[FUNC]
    fdedsa.expect_rejected(runner, lambda n: (getattr(ex.module("naive.py"), FUNC), *make_input(n)),
                           units=p["units"], n=p["n"])
