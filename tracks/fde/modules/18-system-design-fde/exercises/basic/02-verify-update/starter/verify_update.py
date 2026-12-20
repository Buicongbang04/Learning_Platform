from datetime import datetime
from pathlib import Path


class UpdateRejected(ValueError):
    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason


def verify_update(bundle: Path, trusted: dict[str, bytes], threshold: int, installed: str, now: datetime,
                  product: str = "quillo") -> dict:
    raise NotImplementedError
