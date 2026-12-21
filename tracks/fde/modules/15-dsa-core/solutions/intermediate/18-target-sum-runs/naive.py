def count_runs(deltas: list[int], k: int) -> int:
    count = 0
    for i in range(len(deltas)):
        total = 0
        for j in range(i, len(deltas)):
            total += deltas[j]
            if total == k:
                count += 1
    return count
