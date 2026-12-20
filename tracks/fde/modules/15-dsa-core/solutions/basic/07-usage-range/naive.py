def range_totals(daily: list[int], queries: list[tuple[int, int]]) -> list[int]:
    out = []
    for lo, hi in queries:
        if not 0 <= lo <= hi < len(daily):
            raise ValueError(f"câu hỏi sai: ({lo}, {hi}) với {len(daily)} ngày")
        out.append(sum(daily[lo:hi + 1]))
    return out
