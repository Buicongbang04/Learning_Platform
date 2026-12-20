import heapq
from collections import Counter


def top_talkers(lines: list[str], k: int) -> list[tuple[str, int]]:
    if k <= 0:
        return []
    counts = Counter(line.split()[0] for line in lines if line.strip())
    return heapq.nsmallest(k, counts.items(), key=lambda item: (-item[1], item[0]))


def first_unique_code(codes: list[str]) -> int:
    counts = Counter(codes)
    return next((i for i, code in enumerate(codes) if counts[code] == 1), -1)


def has_close_pair(timestamps: list[int], gap: int) -> bool:
    if gap < 0:
        raise ValueError(f"gap phải ≥ 0, đang là {gap}")
    ordered = sorted(timestamps)
    return any(b - a <= gap for a, b in zip(ordered, ordered[1:]))
