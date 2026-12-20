import heapq


def install_order(deps: dict[str, list[str]]) -> list[str]:
    waiting = {}
    users = {name: [] for name in deps}
    for name, needs in deps.items():
        unique = set(needs)
        for need in unique:
            if need not in deps:
                raise ValueError(f"{name} phụ thuộc gói không có trong bundle: {need}")
            users[need].append(name)
        waiting[name] = len(unique)
    ready = [name for name, count in waiting.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        name = heapq.heappop(ready)
        order.append(name)
        for user in users[name]:
            waiting[user] -= 1
            if waiting[user] == 0:
                heapq.heappush(ready, user)
    if len(order) < len(deps):
        left = {name for name, count in waiting.items() if count > 0}
        node, seen, path = min(left), {}, []
        while node not in seen:
            seen[node] = len(path)
            path.append(node)
            node = next(need for need in deps[node] if need in left)
        cycle = path[seen[node]:] + [node]
        raise ValueError("bundle có vòng phụ thuộc, chu trình: " + " -> ".join(cycle))
    return order
