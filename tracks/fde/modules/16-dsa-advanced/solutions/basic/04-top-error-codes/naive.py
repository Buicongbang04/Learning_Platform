def top_codes(reports: list[tuple[str, int]], k: int) -> list[tuple[str, int]]:
    totals = {}
    for code, count in reports:
        totals[code] = totals.get(code, 0) + count
    remaining = list(totals.items())
    out = []
    for _ in range(min(max(k, 0), len(remaining))):
        best = min(range(len(remaining)), key=lambda i: (-remaining[i][1], remaining[i][0]))
        out.append(remaining.pop(best))
    return out
