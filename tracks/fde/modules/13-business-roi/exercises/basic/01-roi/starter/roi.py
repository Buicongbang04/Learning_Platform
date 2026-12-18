import argparse
import json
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


def validate(inputs) -> dict:
    # TODO: xem README, mục "Kiểm đầu vào"
    raise NotImplementedError


def annual_benefit(data: dict) -> float:
    # TODO: xem README
    raise NotImplementedError


def annual_cost(data: dict) -> float:
    # TODO: xem README
    raise NotImplementedError


def payback_months(data: dict) -> float | None:
    # TODO: xem README
    raise NotImplementedError


def npv(data: dict) -> float:
    # TODO: xem README
    raise NotImplementedError


def roi(inputs) -> dict:
    # TODO: xem README
    raise NotImplementedError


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
