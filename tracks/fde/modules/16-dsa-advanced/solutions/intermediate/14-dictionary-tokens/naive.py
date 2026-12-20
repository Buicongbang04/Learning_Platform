def tokenize(text: str, vocab: list[str]) -> list[str] | None:
    words = set(vocab)
    n = len(text)
    best = [None] * n + [0]
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n + 1):
            if best[j] is not None and text[i:j] in words and (best[i] is None or best[j] + 1 < best[i]):
                best[i] = best[j] + 1
    if best[0] is None:
        return None
    out, i = [], 0
    while i < n:
        j = next(j for j in range(n, i, -1) if best[j] == best[i] - 1 and text[i:j] in words)
        out.append(text[i:j])
        i = j
    return out
