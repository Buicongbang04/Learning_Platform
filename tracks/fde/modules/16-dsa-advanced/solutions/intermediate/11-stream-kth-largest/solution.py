import heapq


def running_kth(values: list[int], k: int) -> list[int | None]:
    if k < 1:
        raise ValueError(f"k phải ≥ 1, đang là {k}")
    top = []
    out = []
    for value in values:
        if len(top) < k:
            heapq.heappush(top, value)
        elif value > top[0]:
            heapq.heapreplace(top, value)
        out.append(top[0] if len(top) == k else None)
    return out
