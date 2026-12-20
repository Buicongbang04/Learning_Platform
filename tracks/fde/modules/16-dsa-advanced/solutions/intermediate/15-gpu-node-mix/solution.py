def min_nodes(capacities: list[int], target: int) -> int:
    if any(c <= 0 for c in capacities):
        raise ValueError("công suất phải > 0")
    if target <= 0:
        return 0
    if not capacities:
        return -1
    kinds = sorted(set(capacities))
    best = [0] * (target + 1)
    for t in range(1, target + 1):
        best[t] = 1 + min(best[t - c] if t > c else 0 for c in kinds)
    return best[target]
