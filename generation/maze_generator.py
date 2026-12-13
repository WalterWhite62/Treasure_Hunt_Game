from core.terrain import WALL, EMPTY


def carve_maze(grid, rng, loop_chance=0.08):
    """Recursive-backtracker maze on the even-indexed cells.
    A few extra walls are removed so there are loops (several possible routes)."""
    rows, cols = grid.rows, grid.cols
    for r in range(rows):
        for c in range(cols):
            grid.cells[r][c] = WALL

    grid.cells[0][0] = EMPTY
    seen, stack = {(0, 0)}, [(0, 0)]
    while stack:
        r, c = stack[-1]
        options = [(r + dr, c + dc, dr, dc) for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                   if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in seen]
        if not options:
            stack.pop()
            continue
        nr, nc, dr, dc = rng.choice(options)
        grid.cells[r + dr // 2][c + dc // 2] = EMPTY
        grid.cells[nr][nc] = EMPTY
        seen.add((nr, nc))
        stack.append((nr, nc))

    # Even sizes: the goal sits on an odd/odd tile, so open it and link it to the maze.
    gr, gc = grid.goal
    for r, c in ((gr, gc), (gr, gc - 1), (gr - 1, gc)):
        grid.cells[r][c] = EMPTY

    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if grid.cells[r][c] == WALL and rng.random() < loop_chance:
                grid.cells[r][c] = EMPTY
