import argparse
import json
import math
import sys
from pathlib import Path

import yaml

AMOUNTS = ("hours_saved_per_year", "hourly_cost", "errors_avoided_per_year", "cost_per_error", "hardware_cost",
           "operations_per_year", "support_per_year", "discount_rate")
YEARS = ("hardware_life_years", "years")
KEYS = AMOUNTS + YEARS
MAX_YEARS = 10


class InputError(ValueError):
    pass


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate(inputs) -> dict:
    if not isinstance(inputs, dict):
        raise InputError("inputs phải là mapping")
    missing = [key for key in KEYS if key not in inputs]
    if missing:
        raise InputError(f"thiếu khoá: {', '.join(missing)}")
    unknown = sorted(str(key) for key in inputs if key not in KEYS)
    if unknown:
        raise InputError(f"khoá lạ: {', '.join(unknown)}")
    for key in AMOUNTS:
        if not _number(inputs[key]) or inputs[key] < 0:
            raise InputError(f"{key} phải là số hữu hạn ≥ 0, đang là {inputs[key]!r}")
    if inputs["discount_rate"] >= 1:
        raise InputError(f"discount_rate phải < 1, đang là {inputs['discount_rate']!r}")
    for key in YEARS:
        value = inputs[key]
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= MAX_YEARS:
            raise InputError(f"{key} phải là số nguyên từ 1 tới {MAX_YEARS}, đang là {value!r}")
    if inputs["years"] > inputs["hardware_life_years"]:
        raise InputError("years phải ≤ hardware_life_years")
    return dict(inputs)


def annual_benefit(data: dict) -> float:
    return data["hours_saved_per_year"] * data["hourly_cost"] + data["errors_avoided_per_year"] * data["cost_per_error"]


def _running(data: dict) -> float:
    return data["operations_per_year"] + data["support_per_year"]


def annual_cost(data: dict) -> float:
    return data["hardware_cost"] / data["hardware_life_years"] + _running(data)


def _cash(data: dict) -> float:
    return annual_benefit(data) - _running(data)


def payback_months(data: dict) -> float | None:
    cash = _cash(data)
    if cash <= 0:
        return None
    return 12 * data["hardware_cost"] / cash


def npv(data: dict) -> float:
    cash, rate = _cash(data), data["discount_rate"]
    total = -data["hardware_cost"]
    for year in range(1, data["years"] + 1):
        total += cash / (1 + rate) ** year
    return total


def roi(inputs) -> dict:
    data = validate(inputs)
    benefit, cost = annual_benefit(data), annual_cost(data)
    payback = payback_months(data)
    return {"annual_benefit": float(benefit), "annual_cost": float(cost), "annual_net": float(benefit - cost),
            "payback_months": None if payback is None else float(payback), "npv": float(npv(data))}


def load(path: Path) -> dict:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return data["inputs"] if isinstance(data, dict) and "inputs" in data else data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ROI: lợi ích, chi phí, hoàn vốn, NPV")
    parser.add_argument("inputs", type=Path)
    args = parser.parse_args(argv)
    try:
        result = roi(load(args.inputs))
    except (OSError, yaml.YAMLError, ValueError) as error:
        print(f"lỗi: {error}", file=sys.stderr)
        return 1
    out = {key: None if value is None else round(value, 2) for key, value in result.items()}
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
