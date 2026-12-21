import math
from collections.abc import Mapping

TOLERANCE = 1e-9


class PlanError(ValueError):
    pass


def _number(value, where: str, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0 \
            or (positive and value == 0):
        raise PlanError(f"{where} phải là số hữu hạn {'>' if positive else '≥'} 0")
    return float(value)


def plan(inputs: dict) -> dict:
    if not isinstance(inputs, Mapping):
        raise PlanError("đầu vào phải là mapping")
    gpu = inputs.get("gpu")
    if not isinstance(gpu, Mapping):
        raise PlanError("thiếu gpu")
    prefill = _number(gpu.get("prefill_tokens_per_second"), "gpu.prefill_tokens_per_second", positive=True)
    decode = _number(gpu.get("decode_tokens_per_second"), "gpu.decode_tokens_per_second", positive=True)
    cap = _number(inputs.get("utilization_cap"), "utilization_cap", positive=True)
    if cap > 1:
        raise PlanError("utilization_cap phải ≤ 1")
    spare = inputs.get("spare_gpus")
    if isinstance(spare, bool) or not isinstance(spare, int) or spare < 0:
        raise PlanError("spare_gpus phải là số nguyên ≥ 0")
    tenants = inputs.get("tenants")
    if not isinstance(tenants, list) or not tenants:
        raise PlanError("tenants phải là list khác rỗng")
    seconds = {}
    for tenant in tenants:
        name = tenant.get("name") if isinstance(tenant, Mapping) else None
        if not isinstance(name, str) or not name or name in seconds:
            raise PlanError(f"tên tenant rỗng hay trùng: {name!r}")
        rph = _number(tenant.get("peak_requests_per_hour"), f"{name}.peak_requests_per_hour")
        prompt = _number(tenant.get("prompt_tokens"), f"{name}.prompt_tokens")
        output = _number(tenant.get("output_tokens"), f"{name}.output_tokens")
        seconds[name] = rph * (prompt / prefill + output / decode)
    total = sum(seconds.values())
    busy = total / 3600
    serving = math.ceil(busy / cap - TOLERANCE)
    return {
        "busy_gpus": busy,
        "gpus": serving + spare,
        "peak_utilization": busy / serving if serving else 0.0,
        "shares": {name: (value / total if total else 0.0) for name, value in seconds.items()},
    }
