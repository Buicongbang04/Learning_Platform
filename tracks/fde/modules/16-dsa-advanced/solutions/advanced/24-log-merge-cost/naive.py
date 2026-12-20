def merge_cost(sizes: list[int]) -> int:
    if any(s <= 0 for s in sizes):
        raise ValueError("kích thước tệp phải > 0")

    def best(i, j):
        if j - i <= 1:
            return 0
        return min(best(i, k) + best(k, j) for k in range(i + 1, j)) + sum(sizes[i:j])

    return best(0, len(sizes))
