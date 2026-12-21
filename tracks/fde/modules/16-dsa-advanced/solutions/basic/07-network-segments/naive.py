def count_segments(n: int, links: list[tuple[int, int]]) -> int:
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    count = n
    for a, b in links:
        if not (0 <= a < n and 0 <= b < n):
            raise ValueError(f"link ({a}, {b}) ngoài 0 … {n - 1}")
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            count -= 1
    return count
