from collections.abc import Mapping, Sequence
from datetime import date, datetime

GPU_FAMILIES = ("g", "p")
MAX_MINUTES = 120
LIVE_STATES = ("pending", "running")


def _is_gpu(instance_type: str) -> bool:
    family = instance_type.split(".", 1)[0]
    return family[:1] in GPU_FAMILIES and family[1:2].isdigit()


def autostop_problems(instances: Sequence[dict], behaviors: Mapping[str, str], *, now: datetime) -> list[str]:
    if now.tzinfo is None:
        raise ValueError("now phải có múi giờ (UTC), như LaunchTime của EC2")
    problems = []
    for item in instances:
        ident, kind = item["InstanceId"], item.get("InstanceType", "")
        if not _is_gpu(kind) or item.get("State", {}).get("Name") not in LIVE_STATES:
            continue
        tags = {tag["Key"]: tag["Value"] for tag in item.get("Tags") or []}
        if item.get("InstanceLifecycle") != "spot":
            problems.append(f"{ident} ({kind}): không phải spot, không có trần giá")
        if behaviors.get(ident) != "terminate":
            problems.append(f"{ident} ({kind}): tắt từ trong máy sẽ {behaviors.get(ident, 'không rõ')}, không terminate")
        expires = tags.get("fde-expires")
        try:
            expired = expires is None or date.fromisoformat(expires) < now.date()
        except ValueError:
            expired = True
        if expired:
            problems.append(f"{ident} ({kind}): thiếu tag fde-expires hay đã quá hạn ({expires})")
        minutes = (now - item["LaunchTime"]).total_seconds() / 60
        if minutes > MAX_MINUTES:
            problems.append(f"{ident} ({kind}): đã chạy {minutes:.0f} phút, quá {MAX_MINUTES} phút")
    return problems
