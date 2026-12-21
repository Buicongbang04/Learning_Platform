def level_order(root) -> list[list[str]]:
    levels = []
    queue = [(root, 0)] if root is not None else []
    while queue:
        node, depth = queue.pop(0)
        if depth == len(levels):
            levels.append([])
        levels[depth].append(node.name)
        queue.extend((child, depth + 1) for child in node.children)
    return levels
