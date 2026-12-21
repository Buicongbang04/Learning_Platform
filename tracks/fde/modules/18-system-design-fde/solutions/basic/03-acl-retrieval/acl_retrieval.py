import heapq
import math


class Index:
    def __init__(self, docs: list[dict]):
        self._docs = []
        seen = set()
        for doc in docs:
            doc_id, vector, acl = doc["id"], doc["vector"], doc["acl"]
            if doc_id in seen:
                raise ValueError(f"id trùng: {doc_id}")
            seen.add(doc_id)
            norm = math.sqrt(sum(x * x for x in vector))
            if norm == 0:
                raise ValueError(f"vector của {doc_id} bằng 0")
            self._docs.append((doc_id, [x / norm for x in vector], frozenset(acl)))

    def search(self, query: list[float], groups: set[str], k: int) -> list[tuple[str, float]]:
        if k < 1:
            raise ValueError("k phải ≥ 1")
        norm = math.sqrt(sum(x * x for x in query))
        if norm == 0:
            raise ValueError("vector truy vấn bằng 0")
        allowed = set(groups)
        scored = ((sum(a * b for a, b in zip(query, vector)) / norm, doc_id)
                  for doc_id, vector, acl in self._docs if acl & allowed)
        best = heapq.nsmallest(k, scored, key=lambda item: (-item[0], item[1]))
        return [(doc_id, score) for score, doc_id in best]
