def cheapest_network(n: int, links: list[tuple[int, int, int]], required: list[int]) -> tuple[int, list[int]] | None:
    for a, b, cost in links:
        if not (0 <= a < n and 0 <= b < n) or cost < 0:
            raise ValueError(f"link sai: ({a}, {b}, {cost})")
    if any(not 0 <= i < len(links) for i in required):
        raise ValueError("chỉ số link bắt buộc ngoài phạm vi")
    parent = list(range(n))
    size = [1] * n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        return True

    parts = n
    chosen = set(required)
    total = 0
    for i in chosen:
        a, b, cost = links[i]
        total += cost
        parts -= union(a, b)
    for i in sorted((i for i in range(len(links)) if i not in chosen), key=lambda i: links[i][2]):
        if parts <= 1:
            break
        a, b, cost = links[i]
        if union(a, b):
            chosen.add(i)
            total += cost
            parts -= 1
    return (total, sorted(chosen)) if parts <= 1 else None
