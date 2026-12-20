def min_engineers(visits: list[tuple[int, int]]) -> int:
    for start, end in visits:
        if start >= end:
            raise ValueError(f"lịch sai: ({start}, {end})")
    starts = sorted(start for start, _ in visits)
    ends = sorted(end for _, end in visits)
    busy = best = j = 0
    for start in starts:
        while ends[j] <= start:
            j += 1
            busy -= 1
        busy += 1
        best = max(best, busy)
    return best
