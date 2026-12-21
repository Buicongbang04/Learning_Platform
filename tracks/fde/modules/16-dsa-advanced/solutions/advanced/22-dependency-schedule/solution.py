import heapq


def schedule(tasks: dict[str, tuple[int, list[str]]], workers: int) -> dict:
    if workers < 1:
        raise ValueError(f"workers phải ≥ 1, đang là {workers}")
    users = {name: [] for name in tasks}
    waiting = {}
    for name, (duration, deps) in tasks.items():
        if duration < 1:
            raise ValueError(f"{name}: duration phải ≥ 1")
        unique = set(deps)
        for dep in unique:
            if dep not in tasks:
                raise ValueError(f"{name} phụ thuộc việc không có: {dep}")
            users[dep].append(name)
        waiting[name] = len(unique)
    order, left = [], dict(waiting)
    queue = [name for name, count in left.items() if count == 0]
    while queue:
        name = queue.pop()
        order.append(name)
        for user in users[name]:
            left[user] -= 1
            if left[user] == 0:
                queue.append(user)
    if len(order) < len(tasks):
        raise ValueError("vòng phụ thuộc giữa: " + ", ".join(sorted(n for n, c in left.items() if c)))
    level = {}
    for name in reversed(order):
        level[name] = tasks[name][0] + max((level[u] for u in users[name]), default=0)
    ready = [(-level[n], n) for n, c in waiting.items() if c == 0]
    heapq.heapify(ready)
    running, starts, now, free, makespan = [], {}, 0, workers, 0
    while ready or running:
        while ready and free:
            _neg, name = heapq.heappop(ready)
            starts[name] = now
            heapq.heappush(running, (now + tasks[name][0], name))
            free -= 1
        now = running[0][0]
        makespan = max(makespan, now)
        while running and running[0][0] == now:
            _end, name = heapq.heappop(running)
            free += 1
            for user in users[name]:
                waiting[user] -= 1
                if waiting[user] == 0:
                    heapq.heappush(ready, (-level[user], user))
    path = []
    current = min(tasks, key=lambda n: (-level[n], n)) if tasks else None
    while current is not None:
        path.append(current)
        rest = level[current] - tasks[current][0]
        current = min((u for u in users[current] if level[u] == rest), default=None) if rest else None
    return {"makespan": makespan, "starts": starts, "critical_path": path,
            "critical_length": level[path[0]] if path else 0}
