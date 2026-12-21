from collections import deque


def first_repeat_request(ids: list[str]) -> str | None:
    seen = set()
    for request in ids:
        if request in seen:
            return request
        seen.add(request)
    return None


def longest_stable_window(values: list[float], tolerance: float) -> int:
    if tolerance < 0:
        raise ValueError(f"tolerance phải ≥ 0, nhận {tolerance}")
    low, high, start, best = deque(), deque(), 0, 0
    for end, value in enumerate(values):
        while low and values[low[-1]] >= value:
            low.pop()
        low.append(end)
        while high and values[high[-1]] <= value:
            high.pop()
        high.append(end)
        while values[high[0]] - values[low[0]] > tolerance:
            start += 1
            if low[0] < start:
                low.popleft()
            if high[0] < start:
                high.popleft()
        best = max(best, end - start + 1)
    return best


def pair_count_within(latencies: list[int], limit: int) -> int:
    ordered = sorted(latencies)
    left, right, count = 0, len(ordered) - 1, 0
    while left < right:
        if ordered[left] + ordered[right] <= limit:
            count += right - left
            left += 1
        else:
            right -= 1
    return count
