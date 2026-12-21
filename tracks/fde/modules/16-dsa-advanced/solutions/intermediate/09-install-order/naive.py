def install_order(deps: dict[str, list[str]]) -> list[str]:
    for name, needs in deps.items():
        for need in needs:
            if need not in deps:
                raise ValueError(f"{name} phụ thuộc gói không có trong bundle: {need}")
    done, order = set(), []
    while len(order) < len(deps):
        ready = [name for name in deps if name not in done and all(need in done for need in deps[name])]
        if not ready:
            raise ValueError("bundle có vòng phụ thuộc")
        order.append(min(ready))
        done.add(order[-1])
    return order
