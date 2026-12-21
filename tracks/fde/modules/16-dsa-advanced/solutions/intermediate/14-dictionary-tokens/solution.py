def tokenize(text: str, vocab: list[str]) -> list[str] | None:
    words = set(vocab)
    longest = max(map(len, words), default=0)
    n = len(text)
    best = [None] * n + [0]
    for i in range(n - 1, -1, -1):
        for k in range(1, min(longest, n - i) + 1):
            rest = best[i + k]
            if rest is not None and (best[i] is None or rest + 1 < best[i]) and text[i:i + k] in words:
                best[i] = rest + 1
    if best[0] is None:
        return None
    out, i = [], 0
    while i < n:
        for k in range(min(longest, n - i), 0, -1):
            if best[i + k] == best[i] - 1 and text[i:i + k] in words:
                out.append(text[i:i + k])
                i += k
                break
    return out
