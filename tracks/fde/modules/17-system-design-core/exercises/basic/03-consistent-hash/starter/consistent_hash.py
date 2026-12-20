class HashRing:
    def __init__(self, vnodes: int = 200):
        raise NotImplementedError

    def add(self, node: str) -> None:
        raise NotImplementedError

    def remove(self, node: str) -> None:
        raise NotImplementedError

    def lookup(self, key: str) -> str:
        raise NotImplementedError
