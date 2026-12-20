import bisect


def suggest(commands: list[str], queries: list[str], limit: int) -> list[list[str]]:
    ordered = sorted(set(commands))
    out = []
    for prefix in queries:
        start = bisect.bisect_left(ordered, prefix)
        found = []
        for command in ordered[start:start + limit]:
            if not command.startswith(prefix):
                break
            found.append(command)
        out.append(found)
    return out
