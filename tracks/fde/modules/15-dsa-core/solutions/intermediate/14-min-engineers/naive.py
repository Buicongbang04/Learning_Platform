def min_engineers(visits: list[tuple[int, int]]) -> int:
    best = 0
    for start, end in visits:
        if start >= end:
            raise ValueError(f"lịch sai: ({start}, {end})")
        best = max(best, sum(1 for s, e in visits if s <= start < e))
    return best
