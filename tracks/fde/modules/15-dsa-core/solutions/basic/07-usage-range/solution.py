from itertools import accumulate


def range_totals(daily: list[int], queries: list[tuple[int, int]]) -> list[int]:
    prefix = [0, *accumulate(daily)]
    out = []
    for lo, hi in queries:
        if not 0 <= lo <= hi < len(daily):
            raise ValueError(f"câu hỏi sai: ({lo}, {hi}) với {len(daily)} ngày")
        out.append(prefix[hi + 1] - prefix[lo])
    return out
