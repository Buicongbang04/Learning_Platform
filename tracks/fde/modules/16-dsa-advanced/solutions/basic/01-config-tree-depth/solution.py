def config_depth(root) -> int:
    if root is None:
        return 0
    best = 0
    stack = [(root, 1)]
    while stack:
        node, depth = stack.pop()
        if depth > best:
            best = depth
        stack.extend((child, depth + 1) for child in node.children)
    return best
