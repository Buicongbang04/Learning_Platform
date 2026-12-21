from collections.abc import Mapping, Sequence
from datetime import datetime

GPU_FAMILIES = ("g", "p")
MAX_MINUTES = 120


def autostop_problems(instances: Sequence[dict], behaviors: Mapping[str, str], *, now: datetime) -> list[str]:
    raise NotImplementedError
