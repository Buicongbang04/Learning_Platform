def config_diff(old: list[str], new: list[str]) -> list[tuple[str, str]]:
    n, m = len(old), len(new)
    best = None
    stack = [(0, 0, ())]
    while stack:
        i, j, ops = stack.pop()
        if i == n or j == m:
            ops += tuple(("-", line) for line in old[i:]) + tuple(("+", line) for line in new[j:])
            if best is None or sum(op == " " for op, _ in ops) > sum(op == " " for op, _ in best):
                best = ops
        elif old[i] == new[j]:
            stack.append((i + 1, j + 1, ops + ((" ", old[i]),)))
        else:
            stack.append((i + 1, j, ops + (("-", old[i]),)))
            stack.append((i, j + 1, ops + (("+", new[j]),)))
    return list(best)
