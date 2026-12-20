import bisect


def running_kth(values: list[int], k: int) -> list[int | None]:
    if k < 1:
        raise ValueError(f"k phải ≥ 1, đang là {k}")
    top = []
    out = []
    for value in values:
        bisect.insort(top, value)
        if len(top) > k:
            top.pop(0)
        out.append(top[0] if len(top) == k else None)
    return out
