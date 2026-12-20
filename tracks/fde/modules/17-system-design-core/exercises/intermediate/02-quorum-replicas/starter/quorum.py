class QuorumError(RuntimeError):
    pass


class Cluster:
    def __init__(self, n: int):
        raise NotImplementedError

    def fail(self, replica: int) -> None:
        raise NotImplementedError

    def recover(self, replica: int) -> None:
        raise NotImplementedError

    def write(self, key: str, value: str, w: int, order: list[int]) -> bool:
        raise NotImplementedError

    def read(self, key: str, r: int, order: list[int]) -> str | None:
        raise NotImplementedError
