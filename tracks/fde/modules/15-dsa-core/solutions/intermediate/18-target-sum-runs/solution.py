from collections import defaultdict


def count_runs(deltas: list[int], k: int) -> int:
    seen = defaultdict(int)
    seen[0] = 1
    total = count = 0
    for delta in deltas:
        total += delta
        count += seen[total - k]
        seen[total] += 1
    return count
