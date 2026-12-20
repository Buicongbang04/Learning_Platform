def _days_needed(sizes: list[int], quota: int) -> int:
    days, used = 1, 0
    for size in sizes:
        if used + size > quota:
            days += 1
            used = 0
        used += size
    return days


def min_daily_quota(sizes: list[int], days: int) -> int:
    if days < 1:
        raise ValueError(f"days phải ≥ 1, đang là {days}")
    if any(size <= 0 for size in sizes):
        raise ValueError("mọi bundle phải > 0 GB")
    if not sizes:
        return 0
    lo, hi = max(sizes), sum(sizes)
    while lo < hi:
        mid = (lo + hi) // 2
        if _days_needed(sizes, mid) <= days:
            hi = mid
        else:
            lo = mid + 1
    return lo
