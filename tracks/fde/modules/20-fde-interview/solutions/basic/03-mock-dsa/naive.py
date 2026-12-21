def first_repeat_request(ids: list[str]) -> str | None:
    for i, request in enumerate(ids):
        if request in ids[:i]:
            return request
    return None


def longest_stable_window(values: list[float], tolerance: float) -> int:
    if tolerance < 0:
        raise ValueError(f"tolerance phải ≥ 0, nhận {tolerance}")
    best = 0
    for start in range(len(values)):
        low = high = values[start]
        for end in range(start, len(values)):
            low, high = min(low, values[end]), max(high, values[end])
            if high - low > tolerance:
                break
            best = max(best, end - start + 1)
    return best


def pair_count_within(latencies: list[int], limit: int) -> int:
    return sum(1 for i in range(len(latencies)) for j in range(i + 1, len(latencies)) if latencies[i] + latencies[j] <= limit)
