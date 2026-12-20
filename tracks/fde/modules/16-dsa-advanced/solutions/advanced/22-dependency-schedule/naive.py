def schedule(tasks: dict[str, tuple[int, list[str]]], workers: int) -> dict:
    if workers < 1:
        raise ValueError(f"workers phải ≥ 1, đang là {workers}")
    for name, (duration, deps) in tasks.items():
        if duration < 1 or any(d not in tasks for d in deps):
            raise ValueError(f"{name}: dữ liệu sai")
    users = {name: [] for name in tasks}
    for name, (_d, deps) in tasks.items():
        for dep in set(deps):
            users[dep].append(name)
    level, todo = {}, set(tasks)
    while todo:
        done = [n for n in todo if all(u in level for u in users[n])]
        if not done:
            raise ValueError("vòng phụ thuộc")
        for n in done:
            level[n] = tasks[n][0] + max((level[u] for u in users[n]), default=0)
            todo.discard(n)
    starts, finish, now = {}, {}, 0
    while len(starts) < len(tasks):
        busy = sum(1 for n in starts if finish[n] > now)
        ready = sorted((n for n in tasks if n not in starts and all(d in finish and finish[d] <= now for d in tasks[n][1])),
                       key=lambda n: (-level[n], n))
        for name in ready[:workers - busy]:
            starts[name], finish[name] = now, now + tasks[name][0]
        now = min(f for f in finish.values() if f > now)
    path = []
    current = min(tasks, key=lambda n: (-level[n], n)) if tasks else None
    while current is not None:
        path.append(current)
        rest = level[current] - tasks[current][0]
        current = min((u for u in users[current] if level[u] == rest), default=None) if rest else None
    return {"makespan": max(finish.values(), default=0), "starts": starts, "critical_path": path,
            "critical_length": level[path[0]] if path else 0}
