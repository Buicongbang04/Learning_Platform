class QuorumError(RuntimeError):
    pass


class Cluster:
    def __init__(self, n: int):
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError(f"n phải là số nguyên ≥ 1, đang là {n!r}")
        self._n = n
        self._data = [{} for _ in range(n)]
        self._down = set()
        self._version = 0

    def _replica(self, replica: int) -> int:
        if isinstance(replica, bool) or not isinstance(replica, int) or not 0 <= replica < self._n:
            raise ValueError(f"replica {replica!r} ngoài 0 … {self._n - 1}")
        return replica

    def _live(self, size: int, order: list[int]) -> list[int]:
        if isinstance(size, bool) or not isinstance(size, int) or not 1 <= size <= self._n:
            raise ValueError(f"quorum phải trong 1 … {self._n}, đang là {size!r}")
        order = [self._replica(i) for i in order]
        if len(set(order)) != len(order):
            raise ValueError("order có replica lặp")
        return [i for i in order if i not in self._down][:size]

    def fail(self, replica: int) -> None:
        self._down.add(self._replica(replica))

    def recover(self, replica: int) -> None:
        self._down.discard(self._replica(replica))

    def write(self, key: str, value: str, w: int, order: list[int]) -> bool:
        targets = self._live(w, order)
        self._version += 1
        for i in targets:
            self._data[i][key] = (self._version, value)
        return len(targets) == w

    def read(self, key: str, r: int, order: list[int]) -> str | None:
        targets = self._live(r, order)
        if len(targets) < r:
            raise QuorumError(f"chỉ {len(targets)} replica sống trong order, cần {r}")
        found = [self._data[i][key] for i in targets if key in self._data[i]]
        return max(found)[1] if found else None
