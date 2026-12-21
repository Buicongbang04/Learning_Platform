def merge_cost(sizes: list[int]) -> int:
    if any(s <= 0 for s in sizes):
        raise ValueError("kích thước tệp phải > 0")
    n = len(sizes)
    if n <= 1:
        return 0
    prefix = [0]
    for s in sizes:
        prefix.append(prefix[-1] + s)
    cost = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            left, right = cost[i], [cost[k][j] for k in range(i + 1, j + 1)]
            cost[i][j] = min(a + b for a, b in zip(left[i:j], right)) + prefix[j + 1] - prefix[i]
    return cost[0][n - 1]
