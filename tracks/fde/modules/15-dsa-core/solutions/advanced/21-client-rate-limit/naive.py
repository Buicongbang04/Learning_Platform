def throttled(log: list[tuple[int, str]], limit: int, window: int) -> list[int]:
    if limit < 1 or window < 1:
        raise ValueError(f"limit và window phải ≥ 1, đang là {limit}, {window}")
    passed = {}
    blocked = []
    for i, (ts, client) in enumerate(log):
        history = passed.setdefault(client, [])
        if sum(1 for t in history[-limit:] if t > ts - window) < limit:
            history.append(ts)
        else:
            blocked.append(i)
    return blocked
