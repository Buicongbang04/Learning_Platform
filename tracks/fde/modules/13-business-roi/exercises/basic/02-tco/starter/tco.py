import datetime as dt
import math

HOURS_PER_YEAR = 8760
HOURS_PER_MONTH = 730
MAX_YEARS = 10
ONPREM_KEYS = ("server", "gpu", "gpu_count", "maintenance_rate", "power_watts", "pue", "electricity_per_kwh",
               "rack_per_month", "admin_hours_per_month")
CLOUD_KEYS = ("instance_per_hour", "storage_per_gb_month", "egress_per_gb", "admin_hours_per_month")
SHEET_KEYS = ("as_of", "source", "currency", "admin_hourly_cost", "onprem", "cloud")
USAGE_KEYS = ("hours_per_month", "storage_gb", "egress_gb_per_month")
TIE = 1e-6


class PriceError(ValueError):
    pass


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate(sheet, usage, years) -> None:
    # TODO: xem README, mục "Kiểm đầu vào"
    raise NotImplementedError


def onprem(sheet: dict, usage: dict, years: int = 3) -> dict:
    # TODO: xem README
    raise NotImplementedError


def cloud(sheet: dict, usage: dict, years: int = 3) -> dict:
    # TODO: xem README
    raise NotImplementedError


def compare(sheet: dict, usage: dict, years: int = 3) -> dict:
    # TODO: xem README
    raise NotImplementedError
