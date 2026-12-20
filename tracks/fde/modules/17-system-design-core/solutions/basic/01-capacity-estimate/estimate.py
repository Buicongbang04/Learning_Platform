import math
from collections.abc import Mapping

SECONDS_PER_DAY = 86_400
NUMBERS = ("daily_users", "writes_per_user", "reads_per_user", "peak_factor", "bytes_per_write", "bytes_per_read")
COUNTS = ("retention_days", "replication")
KEYS = NUMBERS + COUNTS


class InputError(ValueError):
    pass


def _validate(inputs) -> dict:
    if not isinstance(inputs, Mapping):
        raise InputError("đầu vào phải là mapping")
    missing = [k for k in KEYS if k not in inputs]
    extra = [k for k in inputs if k not in KEYS]
    if missing or extra:
        raise InputError(f"thiếu khoá {missing}, khoá lạ {extra}")
    for key in NUMBERS:
        value = inputs[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise InputError(f"{key} phải là số hữu hạn ≥ 0")
    if inputs["peak_factor"] < 1:
        raise InputError("peak_factor phải ≥ 1")
    for key in COUNTS:
        value = inputs[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise InputError(f"{key} phải là số nguyên ≥ 1")
    return dict(inputs)


def estimate(inputs: dict) -> dict:
    data = _validate(inputs)
    writes_per_day = data["daily_users"] * data["writes_per_user"]
    write_qps = writes_per_day / SECONDS_PER_DAY
    read_qps = data["daily_users"] * data["reads_per_user"] / SECONDS_PER_DAY
    return {
        "write_qps": write_qps,
        "read_qps": read_qps,
        "peak_qps": (write_qps + read_qps) * data["peak_factor"],
        "storage_bytes": writes_per_day * data["bytes_per_write"] * data["retention_days"] * data["replication"],
        "peak_egress_bps": read_qps * data["peak_factor"] * data["bytes_per_read"] * 8,
    }
