import json
import math
import threading
import time
from typing import Any, Callable


class Conflict(ValueError):
    pass


class _Entry:
    def __init__(self, fingerprint: str):
        self.fingerprint = fingerprint
        self.done = threading.Event()
        self.ok = False
        self.response = None
        self.expires = math.inf


class IdempotencyStore:
    def __init__(self, ttl: float, clock: Callable[[], float] = time.monotonic):
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not ttl > 0 or not math.isfinite(ttl):
            raise ValueError(f"ttl phải là số dương hữu hạn, đang là {ttl!r}")
        self._ttl = ttl
        self._clock = clock
        self._lock = threading.Lock()
        self._entries: dict[str, _Entry] = {}

    def run(self, key: str, body: dict, handler: Callable[[dict], Any]) -> Any:
        fingerprint = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        while True:
            with self._lock:
                entry = self._entries.get(key)
                if entry is not None and entry.done.is_set() and (not entry.ok or self._clock() >= entry.expires):
                    del self._entries[key]
                    entry = None
                if entry is not None and entry.fingerprint != fingerprint:
                    raise Conflict(f"khoá {key!r} đã dùng cho một yêu cầu khác")
                if entry is None:
                    entry = self._entries[key] = _Entry(fingerprint)
                    owner = True
                else:
                    owner = False
            if not owner:
                entry.done.wait()
                if entry.ok:
                    return entry.response
                continue
            try:
                response = handler(body)
            except BaseException:
                with self._lock:
                    if self._entries.get(key) is entry:
                        del self._entries[key]
                    entry.done.set()
                raise
            with self._lock:
                entry.response, entry.ok = response, True
                entry.expires = self._clock() + self._ttl
                entry.done.set()
            return response
