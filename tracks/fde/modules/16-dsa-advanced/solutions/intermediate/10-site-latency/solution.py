import heapq


def min_latency(n: int, links: list[tuple[int, int, int]], src: int, dst: int) -> int:
    if not (0 <= src < n and 0 <= dst < n):
        raise ValueError(f"src/dst ngoài 0 … {n - 1}")
    adjacent = [[] for _ in range(n)]
    for a, b, ms in links:
        if not (0 <= a < n and 0 <= b < n) or ms < 0:
            raise ValueError(f"đường sai: ({a}, {b}, {ms})")
        adjacent[a].append((b, ms))
        adjacent[b].append((a, ms))
    best = [None] * n
    best[src] = 0
    heap = [(0, src)]
    while heap:
        dist, node = heapq.heappop(heap)
        if node == dst:
            return dist
        if dist > best[node]:
            continue
        for nxt, ms in adjacent[node]:
            total = dist + ms
            if best[nxt] is None or total < best[nxt]:
                best[nxt] = total
                heapq.heappush(heap, (total, nxt))
    return -1
