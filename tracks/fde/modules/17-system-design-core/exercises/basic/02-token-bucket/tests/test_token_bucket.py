import threading

import pytest

from testkit import Exercise

ex = Exercise(__file__)


class FakeClock:
    def __init__(self, now=100.0):
        self.now = now

    def __call__(self):
        return self.now


def bucket(capacity, rate, clock=None):
    return ex.module("token_bucket.py").TokenBucket(capacity, rate, clock=clock or FakeClock())


def test_starts_full_then_rejects():
    b = bucket(5, 1)
    assert [b.allow() for _ in range(6)] == [True] * 5 + [False]


def test_refill_over_time():
    clock = FakeClock()
    b = bucket(5, 2, clock)
    assert sum(b.allow() for _ in range(5)) == 5
    clock.now += 1
    assert [b.allow() for _ in range(3)] == [True, True, False]


def test_refill_capped_at_capacity():
    clock = FakeClock()
    b = bucket(3, 10, clock)
    b.allow()
    clock.now += 3600
    assert [b.allow() for _ in range(4)] == [True, True, True, False]


def test_fractional_refill():
    clock = FakeClock()
    b = bucket(1, 0.5, clock)
    assert b.allow()
    clock.now += 1
    assert not b.allow(), "0,5 token chưa đủ cho 1 request"
    clock.now += 1
    assert b.allow()


def test_cost_and_failed_attempt_keeps_tokens():
    b = bucket(5, 0)
    assert b.allow(3)
    assert not b.allow(3), "còn 2 token, xin 3 thì từ chối"
    assert b.allow(2), "lần bị từ chối không được trừ token"
    assert not b.allow(1)


def test_clock_going_backwards():
    clock = FakeClock()
    b = bucket(2, 1, clock)
    assert b.allow() and b.allow()
    clock.now -= 50
    assert not b.allow(), "đồng hồ lùi không được nạp thêm token"
    clock.now += 51
    assert b.allow(), "sau khi đồng hồ chạy tiếp quá mốc cũ 1 giây thì có 1 token"
    assert not b.allow()


def test_rate_zero_never_refills():
    clock = FakeClock()
    b = bucket(2, 0, clock)
    b.allow(), b.allow()
    clock.now += 10**6
    assert not b.allow()


def test_default_clock():
    module = ex.module("token_bucket.py")
    b = module.TokenBucket(2, 0)
    assert [b.allow(), b.allow(), b.allow()] == [True, True, False]


@pytest.mark.parametrize(("capacity", "rate", "cost"), [
    pytest.param(0, 1, 1, id="capacity-0"),
    pytest.param(-1, 1, 1, id="capacity-am"),
    pytest.param(True, 1, 1, id="capacity-bool"),
    pytest.param(5, -1, 1, id="rate-am"),
    pytest.param(5, float("inf"), 1, id="rate-vo-cung"),
    pytest.param(5, 1, 0, id="cost-0"),
    pytest.param(5, 1, 6, id="cost-lon-hon-capacity"),
])
def test_invalid_arguments(capacity, rate, cost):
    module = ex.module("token_bucket.py")
    with pytest.raises(ValueError):
        module.TokenBucket(capacity, rate, clock=FakeClock()).allow(cost)


def test_threads_never_exceed_capacity():
    b = bucket(100, 0)
    granted, lock = [], threading.Lock()
    start = threading.Barrier(20)

    def work():
        start.wait()
        count = sum(b.allow() for _ in range(200))
        with lock:
            granted.append(count)

    threads = [threading.Thread(target=work) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert len(granted) == 20, "có luồng không xong trong 30 s (khoá chết?)"
    assert sum(granted) == 100, f"20 luồng được cấp {sum(granted)} lần, hạn mức là 100"
