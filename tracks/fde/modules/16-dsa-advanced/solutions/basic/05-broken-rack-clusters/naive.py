def count_clusters(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    label = {(r, c): r * cols + c for r in range(rows) for c in range(cols) if grid[r][c] == "#"}
    changed = True
    while changed:
        changed = False
        for (r, c), value in label.items():
            best = min([value] + [label[p] for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if p in label])
            if best < value:
                label[(r, c)] = best
                changed = True
    return len(set(label.values()))
