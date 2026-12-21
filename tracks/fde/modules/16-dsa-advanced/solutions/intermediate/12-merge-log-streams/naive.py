def merge_streams(streams: list[list[tuple[int, str]]]) -> list[tuple[int, str]]:
    heads = [0] * len(streams)
    out = []
    while True:
        best = None
        for i, stream in enumerate(streams):
            if heads[i] < len(stream) and (best is None or stream[heads[i]][0] < streams[best][heads[best]][0]):
                best = i
        if best is None:
            return out
        out.append(streams[best][heads[best]])
        heads[best] += 1
