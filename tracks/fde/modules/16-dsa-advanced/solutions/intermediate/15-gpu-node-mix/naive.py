def min_nodes(capacities: list[int], target: int) -> int:
    if any(c <= 0 for c in capacities):
        raise ValueError("công suất phải > 0")
    if target <= 0:
        return 0
    if not capacities:
        return -1
    count, reach = 0, {0}
    while True:
        count += 1
        reach = {min(target, s + c) for s in reach for c in capacities}
        if target in reach:
            return count
