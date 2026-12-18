import csv
import math
from pathlib import Path

import numpy as np

MIN_MINUTES = 10
FENCE = 3.0
MIN_GROUP = 4
SEED = 2026
BOOTSTRAP = 10000
LEVEL = 0.95
MARGIN = 5.0
Z95 = 1.96


def read_log(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def tukey_outliers(values: list[float], k: float = FENCE) -> list[int]:
    # TODO: xem README, mục "Quy tắc ngoại lai"
    raise NotImplementedError


def bootstrap_ci(values: list[float], seed: int = SEED, n_boot: int = BOOTSTRAP,
                 level: float = LEVEL) -> tuple[float, float]:
    # TODO: xem README, mục "Bootstrap"
    raise NotImplementedError


def required_n(sd: float, margin: float, z: float = Z95) -> int:
    # TODO: xem README
    raise NotImplementedError


def summarize(rows: list[dict], seed: int = SEED, n_boot: int = BOOTSTRAP, level: float = LEVEL,
              margin: float = MARGIN) -> dict:
    # TODO: xem README
    raise NotImplementedError
