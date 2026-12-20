def cheapest_network(n: int, links: list[tuple[int, int, int]], required: list[int]) -> tuple[int, list[int]] | None:
    for a, b, cost in links:
        if not (0 <= a < n and 0 <= b < n) or cost < 0:
            raise ValueError(f"link sai: ({a}, {b}, {cost})")
    if any(not 0 <= i < len(links) for i in required):
        raise ValueError("chỉ số link bắt buộc ngoài phạm vi")
    label = list(range(n))

    def join(a, b):
        old, new = label[a], label[b]
        if old == new:
            return False
        for x in range(n):
            if label[x] == old:
                label[x] = new
        return True

    chosen, total = set(required), 0
    for i in chosen:
        total += links[i][2]
        join(links[i][0], links[i][1])
    for i in sorted((i for i in range(len(links)) if i not in chosen), key=lambda i: links[i][2]):
        if join(links[i][0], links[i][1]):
            chosen.add(i)
            total += links[i][2]
    return (total, sorted(chosen)) if len(set(label)) <= 1 else None
