import heapq
from collections import Counter


def top_codes(reports: list[tuple[str, int]], k: int) -> list[tuple[str, int]]:
    if k <= 0:
        return []
    totals = Counter()
    for code, count in reports:
        totals[code] += count
    return heapq.nsmallest(k, totals.items(), key=lambda item: (-item[1], item[0]))
