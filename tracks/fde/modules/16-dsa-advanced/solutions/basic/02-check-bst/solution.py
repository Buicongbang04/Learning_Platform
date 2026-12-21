def is_valid_bst(root) -> bool:
    stack = [(root, None, None)]
    while stack:
        node, lo, hi = stack.pop()
        if node is None:
            continue
        if (lo is not None and node.key <= lo) or (hi is not None and node.key >= hi):
            return False
        stack.append((node.left, lo, node.key))
        stack.append((node.right, node.key, hi))
    return True
