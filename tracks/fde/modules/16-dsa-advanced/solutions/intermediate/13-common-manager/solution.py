def common_manager(manager: dict[str, str | None], queries: list[tuple[str, str]]) -> list[str]:
    names = list(manager)
    index = {name: i for i, name in enumerate(names)}
    reports = [[] for _ in names]
    root = None
    for name, boss in manager.items():
        if boss is None:
            root = index[name]
        else:
            reports[index[boss]].append(index[name])
    parent = [index[boss] if boss is not None else index[name] for name, boss in manager.items()]
    depth = [0] * len(names)
    order = [root] if root is not None else []
    for v in order:
        for child in reports[v]:
            depth[child] = depth[v] + 1
            order.append(child)
    up = [parent]
    while (1 << len(up)) <= max(depth, default=0):
        prev = up[-1]
        up.append([prev[prev[v]] for v in range(len(names))])
    out = []
    for a, b in queries:
        if a not in index or b not in index:
            raise ValueError(f"không có trong sơ đồ: {a if a not in index else b}")
        u, v = index[a], index[b]
        if depth[u] < depth[v]:
            u, v = v, u
        gap, j = depth[u] - depth[v], 0
        while gap:
            if gap & 1:
                u = up[j][u]
            gap >>= 1
            j += 1
        if u != v:
            for level in reversed(up):
                if level[u] != level[v]:
                    u, v = level[u], level[v]
            u = parent[u]
        out.append(names[u])
    return out
