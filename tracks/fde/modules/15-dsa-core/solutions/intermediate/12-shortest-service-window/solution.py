def shortest_cover(events: list[str], required: set[str]) -> tuple[int, int] | None:
    if not required:
        raise ValueError("required rỗng")
    count = dict.fromkeys(required, 0)
    have = 0
    best = None
    left = 0
    for right, service in enumerate(events):
        if service in count:
            count[service] += 1
            if count[service] == 1:
                have += 1
        while have == len(required):
            if best is None or right - left < best[1] - best[0]:
                best = (left, right)
            gone = events[left]
            if gone in count:
                count[gone] -= 1
                if count[gone] == 0:
                    have -= 1
            left += 1
    return best
