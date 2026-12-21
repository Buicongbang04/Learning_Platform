def coverage_gaps(shards: list[list[tuple[int, int]]], lo: int, hi: int) -> list[tuple[int, int]]:
    if lo > hi:
        raise ValueError(f"kỳ kiểm toán sai: [{lo}, {hi})")
    spans = []
    for shard in shards:
        for start, end in shard:
            if start >= end:
                raise ValueError(f"khoảng sai: ({start}, {end})")
            spans.append((start, end))
    gaps = []
    point = lo
    while point < hi:
        cover = [end for start, end in spans if start <= point < end]
        if cover:
            point = max(cover)
            continue
        nxt = min([start for start, _ in spans if start > point] + [hi])
        gaps.append((point, nxt))
        point = nxt
    return gaps
