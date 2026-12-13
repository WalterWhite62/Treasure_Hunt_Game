from collections import deque


def is_solvable(grid):
    """BFS reachability check from start to goal."""
    if not (grid.passable(grid.start) and grid.passable(grid.goal)):
        return False
    seen, frontier = {grid.start}, deque([grid.start])
    while frontier:
        cur = frontier.popleft()
        if cur == grid.goal:
            return True
        for nxt, _ in grid.neighbors(cur):
            if nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return False
