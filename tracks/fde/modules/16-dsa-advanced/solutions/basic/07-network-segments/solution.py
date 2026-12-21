def count_segments(n: int, links: list[tuple[int, int]]) -> int:
    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    for a, b in links:
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError(f"link ({a}, {b}) ngoài 0 … {n - 1}")
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        count -= 1
    return count
