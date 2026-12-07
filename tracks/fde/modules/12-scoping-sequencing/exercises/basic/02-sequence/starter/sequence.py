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


def sequence(items) -> list[str]:
    # TODO: xem README
    raise NotImplementedError
