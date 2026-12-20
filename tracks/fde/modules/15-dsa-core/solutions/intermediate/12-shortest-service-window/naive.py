def shortest_cover(events: list[str], required: set[str]) -> tuple[int, int] | None:
    if not required:
        raise ValueError("required rỗng")
    best = None
    for start in range(len(events)):
        seen = set()
        for end in range(start, len(events)):
            if events[end] in required:
                seen.add(events[end])
            if len(seen) == len(required):
                if best is None or end - start < best[1] - best[0]:
                    best = (start, end)
                break
    return best
