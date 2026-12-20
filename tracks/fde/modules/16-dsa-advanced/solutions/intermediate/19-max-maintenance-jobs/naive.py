def max_jobs(jobs: list[tuple[int, int]]) -> int:
    for start, end in jobs:
        if start >= end:
            raise ValueError(f"job sai: ({start}, {end})")
    ordered = sorted(jobs, key=lambda job: job[1])
    best = [0] * (len(ordered) + 1)
    for i, (start, _end) in enumerate(ordered, 1):
        j = i - 1
        while j > 0 and ordered[j - 1][1] > start:
            j -= 1
        best[i] = max(best[i - 1], best[j] + 1)
    return best[-1]
