def longest_unique_run(s: str) -> tuple[int, int]:
    last = {}
    left = 0
    best = (0, 0)
    for right, ch in enumerate(s):
        if last.get(ch, -1) >= left:
            left = last[ch] + 1
        last[ch] = right
        if right - left + 1 > best[1]:
            best = (left, right - left + 1)
    return best
