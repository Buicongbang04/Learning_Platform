import math
from collections.abc import Mapping

ONPREM_KEYS = ("hardware_cost", "hardware_life_years", "operations_per_year")


def _positive(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} phải là số dương, nhận {value!r}")
    return float(value)


def _utilization(value: float) -> float:
    value = _positive("utilization", value)
    if value > 1:
        raise ValueError(f"utilization trong (0, 1], nhận {value}")
    return value


def usd_per_million_tokens(price_per_hour: float, tokens_per_s: float, utilization: float = 1.0) -> float:
    price = _positive("price_per_hour", price_per_hour)
    tokens_per_hour = _positive("tokens_per_s", tokens_per_s) * 3600 * _utilization(utilization)
    return price / tokens_per_hour * 1_000_000


def _onprem_usd_per_year(inputs: Mapping, usd_per_vnd: float) -> float:
    if not isinstance(inputs, Mapping):
        raise ValueError("inputs phải là mapping như khối inputs của reports/roi.md")
    missing = [key for key in ONPREM_KEYS if key not in inputs]
    if missing:
        raise ValueError(f"inputs thiếu khoá {missing}")
    hardware = _positive("hardware_cost", inputs["hardware_cost"])
    life = _positive("hardware_life_years", inputs["hardware_life_years"])
    operations = inputs["operations_per_year"]
    if isinstance(operations, bool) or not isinstance(operations, (int, float)) or operations < 0:
        raise ValueError(f"operations_per_year phải là số ≥ 0, nhận {operations!r}")
    return (hardware / life + operations) * _positive("usd_per_vnd", usd_per_vnd)


def onprem_usd_per_million_tokens(inputs: Mapping, tokens_per_s: float, *, usd_per_vnd: float, utilization: float,
                                  hours_per_year: float = 8760) -> float:
    tokens = _positive("tokens_per_s", tokens_per_s) * 3600 * _positive("hours_per_year", hours_per_year)
    return _onprem_usd_per_year(inputs, usd_per_vnd) / (tokens * _utilization(utilization)) * 1_000_000


def breakeven_million_tokens_per_month(price_per_hour: float, cloud_tokens_per_s: float, inputs: Mapping, *,
                                       usd_per_vnd: float) -> float:
    monthly = _onprem_usd_per_year(inputs, usd_per_vnd) / 12
    return monthly / usd_per_million_tokens(price_per_hour, cloud_tokens_per_s)
