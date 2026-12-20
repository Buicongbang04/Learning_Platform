def config_depth(root) -> int:
    if root is None:
        return 0
    parent = {id(root): None}
    nodes = [root]
    stack = [root]
    while stack:
        node = stack.pop()
        for child in node.children:
            parent[id(child)] = node
            nodes.append(child)
            stack.append(child)
    best = 0
    for node in nodes:
        if node.children:
            continue
        depth, up = 0, node
        while up is not None:
            depth += 1
            up = parent[id(up)]
        best = max(best, depth)
    return best
