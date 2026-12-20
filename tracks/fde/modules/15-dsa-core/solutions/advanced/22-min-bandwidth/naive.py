def min_daily_quota(sizes: list[int], days: int) -> int:
    if days < 1:
        raise ValueError(f"days phải ≥ 1, đang là {days}")
    if any(size <= 0 for size in sizes):
        raise ValueError("mọi bundle phải > 0 GB")
    if not sizes:
        return 0
    quota = max(sizes)
    while True:
        needed, used = 1, 0
        for size in sizes:
            if used + size > quota:
                needed += 1
                used = 0
            used += size
        if needed <= days:
            return quota
        quota += 1
