import heapq


def merge_streams(streams: list[list[tuple[int, str]]]) -> list[tuple[int, str]]:
    heap = [(stream[0][0], i, 0) for i, stream in enumerate(streams) if stream]
    heapq.heapify(heap)
    out = []
    while heap:
        _ts, i, j = heap[0]
        out.append(streams[i][j])
        if j + 1 < len(streams[i]):
            heapq.heapreplace(heap, (streams[i][j + 1][0], i, j + 1))
        else:
            heapq.heappop(heap)
    return out
