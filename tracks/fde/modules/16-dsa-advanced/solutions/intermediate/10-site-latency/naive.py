def min_latency(n: int, links: list[tuple[int, int, int]], src: int, dst: int) -> int:
    if not (0 <= src < n and 0 <= dst < n):
        raise ValueError(f"src/dst ngoài 0 … {n - 1}")
    adjacent = [[] for _ in range(n)]
    for a, b, ms in links:
        if not (0 <= a < n and 0 <= b < n) or ms < 0:
            raise ValueError(f"đường sai: ({a}, {b}, {ms})")
        adjacent[a].append((b, ms))
        adjacent[b].append((a, ms))
    inf = float("inf")
    dist = [inf] * n
    dist[src] = 0
    done = [False] * n
    for _ in range(n):
        node = min((i for i in range(n) if not done[i]), key=dist.__getitem__)
        if dist[node] == inf:
            break
        if node == dst:
            return dist[node]
        done[node] = True
        for nxt, ms in adjacent[node]:
            dist[nxt] = min(dist[nxt], dist[node] + ms)
    return -1 if dist[dst] == inf else dist[dst]
