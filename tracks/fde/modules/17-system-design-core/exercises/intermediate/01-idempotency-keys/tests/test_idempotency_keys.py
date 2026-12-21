import threading
import time

import pytest

from testkit import Exercise

ex = Exercise(__file__)


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class Counting:
    def __init__(self, delay=0.0, fail_first=0):
        self.calls, self.delay, self.fail_first = 0, delay, fail_first
        self.lock = threading.Lock()

    def __call__(self, body):
        with self.lock:
            self.calls += 1
            attempt = self.calls
        time.sleep(self.delay)
        if attempt <= self.fail_first:
            raise ConnectionError("hệ thống lõi của khách tạm lỗi")
        return {"payment_id": f"pay-{attempt}", "amount": body.get("amount")}


def store(ttl=60.0, clock=None):
    return ex.module("idempotency.py").IdempotencyStore(ttl, clock or FakeClock())


def test_same_key_same_body_runs_once():
    s, handler = store(), Counting()
    first = s.run("k1", {"amount": 500, "to": "acc-9"}, handler)
    again = s.run("k1", {"to": "acc-9", "amount": 500}, handler)
    assert first == again == {"payment_id": "pay-1", "amount": 500}
    assert handler.calls == 1, "lặp lại cùng khoá, cùng body (khác thứ tự khoá JSON) không được chạy lại"


def test_different_keys_independent():
    s, handler = store(), Counting()
    assert s.run("a", {"amount": 1}, handler) != s.run("b", {"amount": 1}, handler)
    assert handler.calls == 2


def test_same_key_different_body_conflicts():
    module = ex.module("idempotency.py")
    s, handler = store(), Counting()
    s.run("k1", {"amount": 500}, handler)
    with pytest.raises(module.Conflict) as excinfo:
        s.run("k1", {"amount": 900}, handler)
    assert isinstance(excinfo.value, ValueError)
    assert handler.calls == 1


def test_ttl_expiry_runs_again():
    clock = FakeClock()
    s, handler = store(ttl=30, clock=clock), Counting()
    s.run("k1", {"amount": 1}, handler)
    clock.now += 29.9
    s.run("k1", {"amount": 1}, handler)
    assert handler.calls == 1
    clock.now += 0.1
    assert s.run("k1", {"amount": 2}, handler)["payment_id"] == "pay-2", "hết TTL thì khoá dùng lại được, kể cả body khác"


def test_failure_not_cached():
    s, handler = store(), Counting(fail_first=1)
    with pytest.raises(ConnectionError):
        s.run("k1", {"amount": 1}, handler)
    assert s.run("k1", {"amount": 1}, handler)["payment_id"] == "pay-2"
    assert handler.calls == 2


def test_twenty_threads_execute_once():
    s, handler = store(), Counting(delay=0.2)
    results, start = [], threading.Barrier(20)

    def call():
        start.wait()
        results.append(s.run("k1", {"amount": 7}, handler))

    threads = [threading.Thread(target=call) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert len(results) == 20, "có lời gọi không xong trong 30 s"
    assert handler.calls == 1, f"handler chạy {handler.calls} lần cho cùng một khoá"
    assert all(r == results[0] for r in results)


def test_concurrent_conflict_while_in_flight():
    module = ex.module("idempotency.py")
    s = store()
    started, release = threading.Event(), threading.Event()

    def slow(body):
        started.set()
        release.wait(10)
        return "ok"

    worker = threading.Thread(target=lambda: s.run("k1", {"amount": 1}, slow))
    worker.start()
    assert started.wait(10)
    with pytest.raises(module.Conflict):
        s.run("k1", {"amount": 2}, slow)
    release.set()
    worker.join(10)


def test_waiters_retry_after_failure():
    s, handler = store(), Counting(delay=0.2, fail_first=1)
    outcomes, start = [], threading.Barrier(5)

    def call():
        start.wait()
        try:
            outcomes.append(s.run("k1", {"amount": 3}, handler)["payment_id"])
        except ConnectionError:
            outcomes.append("error")

    threads = [threading.Thread(target=call) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert sorted(outcomes) == ["error"] + ["pay-2"] * 4, outcomes
    assert handler.calls == 2


def test_different_keys_run_in_parallel():
    s = store()
    both = threading.Barrier(2, timeout=5)

    def meet(body):
        both.wait()
        return body["n"]

    results = []
    threads = [threading.Thread(target=lambda n=n: results.append(s.run(f"k{n}", {"n": n}, meet))) for n in (1, 2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    assert sorted(results) == [1, 2], "hai khoá khác nhau phải chạy song song được (đừng giữ khoá chung khi chạy handler)"


@pytest.mark.parametrize("ttl", [0, -5, float("inf"), True])
def test_invalid_ttl(ttl):
    with pytest.raises(ValueError):
        store(ttl=ttl)
