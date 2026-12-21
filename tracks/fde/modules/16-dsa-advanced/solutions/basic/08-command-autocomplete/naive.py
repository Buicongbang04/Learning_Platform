def suggest(commands: list[str], queries: list[str], limit: int) -> list[list[str]]:
    trie = {}
    for command in set(commands):
        node = trie
        for ch in command:
            node = node.setdefault(ch, {})
        node["$"] = command
    out = []
    for prefix in queries:
        node = trie
        for ch in prefix:
            node = node.get(ch)
            if node is None:
                break
        found = []
        stack = [node] if node is not None else []
        while stack:
            cur = stack.pop()
            for key, child in cur.items():
                if key == "$":
                    found.append(child)
                else:
                    stack.append(child)
        out.append(sorted(found)[:limit])
    return out
