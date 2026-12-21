class Index:
    def __init__(self, docs: list[dict]):
        raise NotImplementedError

    def search(self, query: list[float], groups: set[str], k: int) -> list[tuple[str, float]]:
        raise NotImplementedError
