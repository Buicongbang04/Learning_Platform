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
    if len(values) < MIN_GROUP:
        return []
    x = np.asarray(values, dtype=float)
    q1, q3 = np.percentile(x, [25, 75])
    low, high = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
    return [i for i, value in enumerate(x) if value < low or value > high]


def bootstrap_ci(values: list[float], seed: int = SEED, n_boot: int = BOOTSTRAP,
                 level: float = LEVEL) -> tuple[float, float]:
    if len(values) < 1:
        raise ValueError("bootstrap cần ít nhất 1 giá trị")
    if not isinstance(n_boot, int) or isinstance(n_boot, bool) or n_boot < 1:
        raise ValueError("n_boot phải là số nguyên ≥ 1")
    if not 0 < level < 1:
        raise ValueError("level phải nằm trong (0, 1)")
    x = np.asarray(values, dtype=float)
    idx = np.random.default_rng(seed).integers(0, len(x), size=(n_boot, len(x)))
    means = x[idx].mean(axis=1)
    low, high = np.percentile(means, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    return float(low), float(high)


def required_n(sd: float, margin: float, z: float = Z95) -> int:
    if not margin > 0:
        raise ValueError("margin phải > 0")
    if not sd >= 0:
        raise ValueError("sd phải ≥ 0")
    return math.ceil((z * sd / margin) ** 2)


def _minutes(row: dict, n: int) -> tuple[str, str, float]:
    ident = (row.get("contract_id") or "").strip()
    kind = (row.get("contract_type") or "").strip()
    if not ident or not kind:
        raise ValueError(f"dòng {n}: thiếu contract_id hoặc contract_type")
    try:
        minutes = float(row.get("minutes"))
    except (TypeError, ValueError):
        raise ValueError(f"{ident}: minutes không phải số") from None
    if not math.isfinite(minutes):
        raise ValueError(f"{ident}: minutes không phải số hữu hạn")
    return ident, kind, minutes


def summarize(rows: list[dict], seed: int = SEED, n_boot: int = BOOTSTRAP, level: float = LEVEL,
              margin: float = MARGIN) -> dict:
    parsed = [_minutes(row, n) for n, row in enumerate(rows, 1)]
    invalid = [ident for ident, _, minutes in parsed if minutes < MIN_MINUTES]
    valid = [item for item in parsed if item[2] >= MIN_MINUTES]
    groups: dict[str, list[int]] = {}
    for i, (_, kind, _) in enumerate(valid):
        groups.setdefault(kind, []).append(i)
    flagged = set()
    for members in groups.values():
        flagged.update(members[j] for j in tukey_outliers([valid[i][2] for i in members]))
    outliers = [valid[i][0] for i in sorted(flagged)]
    kept = [item for i, item in enumerate(valid) if i not in flagged]
    if len(kept) < 2:
        raise ValueError("cần ít nhất 2 dòng hợp lệ sau khi loại")
    x = np.array([minutes for _, _, minutes in kept])
    sd = float(np.std(x, ddof=1))
    low, high = bootstrap_ci(list(x), seed=seed, n_boot=n_boot, level=level)
    by_type = {}
    for kind in sorted({kind for _, kind, _ in kept}):
        values = [minutes for _, k, minutes in kept if k == kind]
        by_type[kind] = {"n": len(values), "mean": float(np.mean(values))}
    return {"n_raw": len(rows), "invalid": invalid, "outliers": outliers, "n_used": len(kept),
            "mean": float(np.mean(x)), "median": float(np.median(x)), "sd": sd, "ci_low": low, "ci_high": high,
            "required_n": required_n(sd, margin), "by_type": by_type}
