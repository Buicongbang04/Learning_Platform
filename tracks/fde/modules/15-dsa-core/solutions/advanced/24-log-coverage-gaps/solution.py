def coverage_gaps(shards: list[list[tuple[int, int]]], lo: int, hi: int) -> list[tuple[int, int]]:
    if lo > hi:
        raise ValueError(f"kỳ kiểm toán sai: [{lo}, {hi})")
    spans = []
    for shard in shards:
        for start, end in shard:
            if start >= end:
                raise ValueError(f"khoảng sai: ({start}, {end})")
            start, end = max(start, lo), min(end, hi)
            if start < end:
                spans.append((start, end))
    gaps = []
    covered = lo
    for start, end in sorted(spans):
        if start > covered:
            gaps.append((covered, start))
        covered = max(covered, end)
    if covered < hi:
        gaps.append((covered, hi))
    return gaps
