def drift_ops(expected: list[str], actual: list[str]) -> tuple[int, list[tuple]]:
    n, m = len(expected), len(actual)
    table = [list(range(m + 1))]
    for i in range(1, n + 1):
        prev, row, token = table[-1], [i], expected[i - 1]
        for j in range(1, m + 1):
            row.append(min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (token != actual[j - 1])))
        table.append(row)
    ops, i, j = [], n, m
    while i or j:
        here = table[i][j]
        if i and j and here == table[i - 1][j - 1] + (expected[i - 1] != actual[j - 1]):
            same = expected[i - 1] == actual[j - 1]
            ops.append(("keep", expected[i - 1]) if same else ("sub", expected[i - 1], actual[j - 1]))
            i, j = i - 1, j - 1
        elif i and here == table[i - 1][j] + 1:
            ops.append(("del", expected[i - 1]))
            i -= 1
        else:
            ops.append(("ins", actual[j - 1]))
            j -= 1
    return table[n][m], ops[::-1]
