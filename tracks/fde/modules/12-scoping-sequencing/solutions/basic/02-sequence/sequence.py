import heapq

LEVELS = range(1, 6)


class CycleError(ValueError):
    def __init__(self, cycle: list[str]):
        self.cycle = list(cycle)
        super().__init__("chu trình phụ thuộc: " + " -> ".join([*self.cycle, self.cycle[0]]))


class UnknownDependencyError(ValueError):
    def __init__(self, item: str, dep: str):
        self.item, self.dep = item, dep
        super().__init__(f"{item}: phụ thuộc {dep!r} không có trong backlog")


def _level(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value in LEVELS


def check(items) -> dict[str, list[str]]:
    if not isinstance(items, list) or not items:
        raise ValueError("cần một danh sách việc không rỗng")
    deps: dict[str, list[str]] = {}
    for n, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError(f"việc thứ {n} phải là mapping")
        ident = item.get("id")
        if not isinstance(ident, str) or not ident:
            raise ValueError(f"việc thứ {n} thiếu `id`")
        if ident in deps:
            raise ValueError(f"id trùng: {ident}")
        if not _level(item.get("risk")) or not _level(item.get("value")):
            raise ValueError(f"{ident}: `risk` và `value` phải là số nguyên 1–5")
        listed = item.get("deps") or []
        if not isinstance(listed, list) or not all(isinstance(d, str) for d in listed):
            raise ValueError(f"{ident}: `deps` phải là danh sách id")
        deps[ident] = listed
    for ident, listed in deps.items():
        for dep in listed:
            if dep not in deps:
                raise UnknownDependencyError(ident, dep)
    return deps


def find_cycle(deps: dict[str, list[str]], among: set[str]) -> list[str]:
    start = min(among)
    path, seen = [start], {start: 0}
    while True:
        nxt = min(d for d in deps[path[-1]] if d in among)
        if nxt in seen:
            return path[seen[nxt]:]
        seen[nxt] = len(path)
        path.append(nxt)


def sequence(items) -> list[str]:
    deps = check(items)
    by_id = {item["id"]: item for item in items}
    waiting = {ident: len(set(listed)) for ident, listed in deps.items()}
    users: dict[str, list[str]] = {ident: [] for ident in deps}
    for ident, listed in deps.items():
        for dep in set(listed):
            users[dep].append(ident)
    ready = [(-by_id[i]["risk"], -by_id[i]["value"], i) for i, count in waiting.items() if count == 0]
    heapq.heapify(ready)
    order: list[str] = []
    while ready:
        ident = heapq.heappop(ready)[2]
        order.append(ident)
        for user in users[ident]:
            waiting[user] -= 1
            if waiting[user] == 0:
                heapq.heappush(ready, (-by_id[user]["risk"], -by_id[user]["value"], user))
    if len(order) < len(items):
        raise CycleError(find_cycle(deps, set(deps) - set(order)))
    return order
