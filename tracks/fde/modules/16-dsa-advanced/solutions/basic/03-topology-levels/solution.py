def level_order(root) -> list[list[str]]:
    levels = []
    current = [root] if root is not None else []
    while current:
        levels.append([node.name for node in current])
        current = [child for node in current for child in node.children]
    return levels
