def drift_ops(expected: list[str], actual: list[str]) -> tuple[int, list[tuple]]:
    n, m = len(expected), len(actual)
    best = None
    stack = [(0, 0, 0, ())]
    while stack:
        i, j, cost, ops = stack.pop()
        if best is not None and cost >= best[0]:
            continue
        if i == n and j == m:
            best = (cost, ops)
            continue
        if i < n:
            stack.append((i + 1, j, cost + 1, ops + (("del", expected[i]),)))
        if j < m:
            stack.append((i, j + 1, cost + 1, ops + (("ins", actual[j]),)))
        if i < n and j < m:
            same = expected[i] == actual[j]
            step = ("keep", expected[i]) if same else ("sub", expected[i], actual[j])
            stack.append((i + 1, j + 1, cost + (not same), ops + (step,)))
    return best[0], list(best[1])
