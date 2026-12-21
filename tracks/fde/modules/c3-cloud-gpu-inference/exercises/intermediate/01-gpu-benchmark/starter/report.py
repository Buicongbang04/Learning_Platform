from collections.abc import Sequence
from pathlib import Path


def build_report(bench: Sequence[dict], *, instance_type: str, price_per_hour: float) -> dict:
    raise NotImplementedError


def write_report(path: Path, report: dict) -> None:
    raise NotImplementedError
