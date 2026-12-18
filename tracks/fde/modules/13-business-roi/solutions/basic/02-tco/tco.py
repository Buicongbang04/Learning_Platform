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


def _exact(name: str, data, keys) -> None:
    if not isinstance(data, dict):
        raise PriceError(f"{name} phải là mapping")
    missing = [key for key in keys if key not in data]
    if missing:
        raise PriceError(f"{name}: thiếu khoá {', '.join(missing)}")
    unknown = sorted(str(key) for key in data if key not in keys)
    if unknown:
        raise PriceError(f"{name}: khoá lạ {', '.join(unknown)}")


def _amount(name: str, value) -> None:
    if not _number(value) or value < 0:
        raise PriceError(f"{name} phải là số hữu hạn ≥ 0, đang là {value!r}")


def _date(value) -> bool:
    if isinstance(value, dt.date):
        return True
    if isinstance(value, str):
        try:
            dt.date.fromisoformat(value)
        except ValueError:
            return False
        return True
    return False


def validate(sheet, usage, years) -> None:
    _exact("bảng giá", sheet, SHEET_KEYS)
    if not _date(sheet["as_of"]):
        raise PriceError("as_of phải là ngày YYYY-MM-DD")
    for key in ("source", "currency"):
        if not isinstance(sheet[key], str) or not sheet[key].strip():
            raise PriceError(f"{key} phải là chuỗi không rỗng")
    _amount("admin_hourly_cost", sheet["admin_hourly_cost"])
    _exact("onprem", sheet["onprem"], ONPREM_KEYS)
    _exact("cloud", sheet["cloud"], CLOUD_KEYS)
    for key in ONPREM_KEYS:
        _amount(f"onprem.{key}", sheet["onprem"][key])
    for key in CLOUD_KEYS:
        _amount(f"cloud.{key}", sheet["cloud"][key])
    count = sheet["onprem"]["gpu_count"]
    if not isinstance(count, int) or isinstance(count, bool):
        raise PriceError("onprem.gpu_count phải là số nguyên ≥ 0")
    if sheet["onprem"]["maintenance_rate"] > 1:
        raise PriceError("onprem.maintenance_rate phải ≤ 1 (0,12 là 12%)")
    if sheet["onprem"]["pue"] < 1:
        raise PriceError("onprem.pue phải ≥ 1")
    _exact("usage", usage, USAGE_KEYS)
    for key in USAGE_KEYS:
        _amount(f"usage.{key}", usage[key])
    if usage["hours_per_month"] > HOURS_PER_MONTH:
        raise PriceError(f"usage.hours_per_month phải ≤ {HOURS_PER_MONTH}")
    if not isinstance(years, int) or isinstance(years, bool) or not 1 <= years <= MAX_YEARS:
        raise PriceError(f"years phải là số nguyên từ 1 tới {MAX_YEARS}")


def onprem(sheet: dict, usage: dict, years: int = 3) -> dict:
    validate(sheet, usage, years)
    o = sheet["onprem"]
    capex = o["server"] + o["gpu"] * o["gpu_count"]
    power = o["power_watts"] / 1000 * HOURS_PER_YEAR * o["pue"] * o["electricity_per_kwh"]
    opex = (power + o["maintenance_rate"] * capex + 12 * o["rack_per_month"]
            + 12 * o["admin_hours_per_month"] * sheet["admin_hourly_cost"])
    return {"capex": float(capex), "opex_per_year": float(opex), "total": float(capex + years * opex)}


def _cloud_parts(sheet: dict, usage: dict) -> tuple[float, float]:
    c = sheet["cloud"]
    compute = 12 * usage["hours_per_month"] * c["instance_per_hour"]
    fixed = (12 * usage["storage_gb"] * c["storage_per_gb_month"] + 12 * usage["egress_gb_per_month"] * c["egress_per_gb"]
             + 12 * c["admin_hours_per_month"] * sheet["admin_hourly_cost"])
    return compute, fixed


def cloud(sheet: dict, usage: dict, years: int = 3) -> dict:
    validate(sheet, usage, years)
    compute, fixed = _cloud_parts(sheet, usage)
    opex = compute + fixed
    return {"capex": 0.0, "opex_per_year": float(opex), "total": float(years * opex)}


def compare(sheet: dict, usage: dict, years: int = 3) -> dict:
    a, b = onprem(sheet, usage, years)["total"], cloud(sheet, usage, years)["total"]
    if abs(a - b) <= TIE:
        cheaper = "equal"
    else:
        cheaper = "onprem" if a < b else "cloud"
    _, fixed = _cloud_parts(sheet, usage)
    rate = sheet["cloud"]["instance_per_hour"]
    breakeven = None if rate == 0 else (a - years * fixed) / (years * 12 * rate)
    return {"onprem": a, "cloud": b, "cheaper": cheaper, "saving": abs(a - b),
            "breakeven_hours": None if breakeven is None else float(breakeven)}
