from collections import defaultdict, deque


def throttled(log: list[tuple[int, str]], limit: int, window: int) -> list[int]:
    if limit < 1 or window < 1:
        raise ValueError(f"limit và window phải ≥ 1, đang là {limit}, {window}")
    passed = defaultdict(deque)
    blocked = []
    for i, (ts, client) in enumerate(log):
        recent = passed[client]
        while recent and recent[0] <= ts - window:
            recent.popleft()
        if len(recent) < limit:
            recent.append(ts)
        else:
            blocked.append(i)
    return blocked
