def config_diff(old: list[str], new: list[str]) -> list[tuple[str, str]]:
    n, m = len(old), len(new)
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        row, below, line = table[i], table[i + 1], old[i]
        for j in range(m - 1, -1, -1):
            row[j] = below[j + 1] + 1 if line == new[j] else max(below[j], row[j + 1])
    ops, i, j = [], 0, 0
    while i < n and j < m:
        if old[i] == new[j]:
            ops.append((" ", old[i]))
            i, j = i + 1, j + 1
        elif table[i + 1][j] >= table[i][j + 1]:
            ops.append(("-", old[i]))
            i += 1
        else:
            ops.append(("+", new[j]))
            j += 1
    ops += [("-", line) for line in old[i:]] + [("+", line) for line in new[j:]]
    return ops
