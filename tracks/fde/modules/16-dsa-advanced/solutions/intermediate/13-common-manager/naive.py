def common_manager(manager: dict[str, str | None], queries: list[tuple[str, str]]) -> list[str]:
    out = []
    for a, b in queries:
        if a not in manager or b not in manager:
            raise ValueError(f"không có trong sơ đồ: {a if a not in manager else b}")
        chain = set()
        while a is not None:
            chain.add(a)
            a = manager[a]
        while b not in chain:
            b = manager[b]
        out.append(b)
    return out
