def max_jobs(jobs: list[tuple[int, int]]) -> int:
    for start, end in jobs:
        if start >= end:
            raise ValueError(f"job sai: ({start}, {end})")
    count, free_at = 0, None
    for start, end in sorted(jobs, key=lambda job: job[1]):
        if free_at is None or start >= free_at:
            count += 1
            free_at = end
    return count
