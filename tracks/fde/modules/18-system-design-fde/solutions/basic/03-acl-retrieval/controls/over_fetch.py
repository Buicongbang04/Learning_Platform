import math


class Index:
    def __init__(self, docs: list[dict]):
        self._docs = []
        for doc in docs:
            norm = math.sqrt(sum(x * x for x in doc["vector"]))
            self._docs.append((doc["id"], [x / norm for x in doc["vector"]], frozenset(doc["acl"])))

    def search(self, query: list[float], groups: set[str], k: int) -> list[tuple[str, float]]:
        norm = math.sqrt(sum(x * x for x in query))
        scored = sorted(((sum(a * b for a, b in zip(query, v)) / norm, i, acl) for i, v, acl in self._docs),
                        key=lambda item: (-item[0], item[1]))[:k * 10]
        return [(i, s) for s, i, acl in scored if acl & set(groups)][:k]
