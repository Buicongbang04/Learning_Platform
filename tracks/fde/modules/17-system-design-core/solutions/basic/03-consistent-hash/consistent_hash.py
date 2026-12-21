import bisect
import hashlib


def _point(text: str) -> int:
    return int.from_bytes(hashlib.md5(text.encode("utf-8")).digest()[:8], "big")


class HashRing:
    def __init__(self, vnodes: int = 200):
        if isinstance(vnodes, bool) or not isinstance(vnodes, int) or vnodes < 1:
            raise ValueError(f"vnodes phải là số nguyên ≥ 1, đang là {vnodes!r}")
        self._vnodes = vnodes
        self._points: list[tuple[int, str]] = []
        self._nodes: set[str] = set()

    def add(self, node: str) -> None:
        if node in self._nodes:
            raise ValueError(f"node {node!r} đã có trên vòng")
        self._nodes.add(node)
        for i in range(self._vnodes):
            bisect.insort(self._points, (_point(f"{node}#{i}"), node))

    def remove(self, node: str) -> None:
        if node not in self._nodes:
            raise ValueError(f"node {node!r} không có trên vòng")
        self._nodes.discard(node)
        self._points = [p for p in self._points if p[1] != node]

    def lookup(self, key: str) -> str:
        if not self._points:
            raise LookupError("vòng chưa có node nào")
        i = bisect.bisect_left(self._points, (_point(key), ""))
        return self._points[i % len(self._points)][1]
