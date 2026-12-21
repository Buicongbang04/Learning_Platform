def longest_unique_run(s: str) -> tuple[int, int]:
    best = (0, 0)
    for start in range(len(s)):
        seen = set()
        end = start
        while end < len(s) and s[end] not in seen:
            seen.add(s[end])
            end += 1
        if end - start > best[1]:
            best = (start, end - start)
    return best
