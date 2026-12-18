import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

SEED = 2026
SAMPLES = 20000
PERCENTILES = (50, 80, 90)
TIE = 1e-9


class CycleError(ValueError):
    def __init__(self, cycle: list[str]):
        self.cycle = list(cycle)
        super().__init__("chu trình phụ thuộc: " + " -> ".join([*self.cycle, self.cycle[0]]))


class UnknownDependencyError(ValueError):
    def __init__(self, task: str, dep: str):
        self.task, self.dep = task, dep
        super().__init__(f"{task}: phụ thuộc {dep!r} không có trong danh sách việc")


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _check_fields(tasks) -> list[str]:
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("cần một danh sách việc không rỗng")
    ids: list[str] = []
    for n, task in enumerate(tasks, 1):
        if not isinstance(task, dict):
            raise ValueError(f"việc thứ {n} phải là mapping")
        ident = task.get("id")
        if not isinstance(ident, str) or not ident:
            raise ValueError(f"việc thứ {n} thiếu `id`")
        if ident in ids:
            raise ValueError(f"id trùng: {ident}")
        ids.append(ident)
        o, m, p = (task.get(key) for key in ("o", "m", "p"))
        if not all(_number(x) for x in (o, m, p)):
            raise ValueError(f"{ident}: `o`, `m`, `p` phải là số")
        if not 0 <= o <= m <= p:
            raise ValueError(f"{ident}: cần 0 ≤ o ≤ m ≤ p, đang là o={o}, m={m}, p={p}")
        deps = task.get("deps") or []
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            raise ValueError(f"{ident}: `deps` phải là danh sách id")
    known = set(ids)
    for task in tasks:
        for dep in task.get("deps") or []:
            if dep not in known:
                raise UnknownDependencyError(task["id"], dep)
    return ids


def validate(tasks) -> list[int]:
    # TODO: xem README
    raise NotImplementedError


def critical_path(tasks) -> tuple[float, list[str]]:
    # TODO: xem README
    raise NotImplementedError


def durations(o: float, m: float, p: float, u: np.ndarray) -> np.ndarray:
    # TODO: xem README
    raise NotImplementedError


def simulate(tasks, seed: int = SEED, n: int = SAMPLES) -> np.ndarray:
    # TODO: xem README
    raise NotImplementedError


def percentiles(tasks, seed: int = SEED, n: int = SAMPLES) -> dict[str, float]:
    # TODO: xem README
    raise NotImplementedError


def load(path: Path) -> list[dict]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return data["tasks"] if isinstance(data, dict) and "tasks" in data else data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ước lượng ba điểm + Monte Carlo theo đường găng")
    parser.add_argument("tasks", type=Path)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--n", type=int, default=SAMPLES)
    args = parser.parse_args(argv)
    try:
        tasks = load(args.tasks)
        result = percentiles(tasks, args.seed, args.n)
        days, path = critical_path(tasks)
    except (OSError, yaml.YAMLError, ValueError) as error:
        print(f"lỗi: {error}", file=sys.stderr)
        return 1
    out = {key: round(value, 2) for key, value in result.items()}
    out.update(critical_path=path, critical_path_days=round(days, 2), seed=args.seed, n=args.n)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
