import math
import threading
import time
from typing import Callable


def _positive(name: str, value, *, zero: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
            or value < 0 or (value == 0 and not zero):
        raise ValueError(f"{name} phải là số hữu hạn {'≥' if zero else '>'} 0, đang là {value!r}")
    return float(value)


class TokenBucket:
    def __init__(self, capacity: float, rate: float, clock: Callable[[], float] = time.monotonic):
        self._capacity = _positive("capacity", capacity)
        self._rate = _positive("rate", rate, zero=True)
        self._clock = clock
        self._tokens = self._capacity
        self._last = clock()
        self._lock = threading.Lock()

    def allow(self, cost: float = 1) -> bool:
        cost = _positive("cost", cost)
        if cost > self._capacity:
            raise ValueError(f"cost {cost} lớn hơn capacity {self._capacity}: không bao giờ được phép")
        with self._lock:
            now = self._clock()
            if now > self._last:
                self._tokens = min(self._capacity, self._tokens + (now - self._last) * self._rate)
                self._last = now
            if self._tokens >= cost:
                self._tokens -= cost
                return True
            return False
