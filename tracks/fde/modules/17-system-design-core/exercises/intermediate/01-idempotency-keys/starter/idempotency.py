import time
from typing import Any, Callable


class Conflict(ValueError):
    pass


class IdempotencyStore:
    def __init__(self, ttl: float, clock: Callable[[], float] = time.monotonic):
        raise NotImplementedError

    def run(self, key: str, body: dict, handler: Callable[[dict], Any]) -> Any:
        raise NotImplementedError
