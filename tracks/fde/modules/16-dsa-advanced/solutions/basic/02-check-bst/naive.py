def _keys(node):
    out, stack = [], [node] if node else []
    while stack:
        cur = stack.pop()
        out.append(cur.key)
        stack += [c for c in (cur.left, cur.right) if c is not None]
    return out


def is_valid_bst(root) -> bool:
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        if any(k >= node.key for k in _keys(node.left)) or any(k <= node.key for k in _keys(node.right)):
            return False
        stack += [c for c in (node.left, node.right) if c is not None]
    return True
