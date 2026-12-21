PAIRS = {")": "(", "]": "[", "}": "{"}


def balanced(line: str) -> bool:
    stack = []
    quote = None
    escaped = False
    for ch in line:
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch in "([{":
            stack.insert(0, ch)
        elif ch in PAIRS:
            if not stack or stack.pop(0) != PAIRS[ch]:
                return False
    return not stack and quote is None and not escaped
