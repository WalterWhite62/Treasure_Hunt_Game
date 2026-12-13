from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result

# Pushed in this order, so the LAST one (down) is explored first, then right, up, left.
PUSH_ORDER = [(0, -1), (-1, 0), (0, 1), (1, 0)]


def dfs(grid):
    """Depth-First Search (LIFO stack). Finds a path if one exists, not the best one."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("DFS", started)
    start, goal = grid.start, grid.goal
    stack, came_from, explored = [(start, None)], {}, []
    while stack:
        current, parent = stack.pop()
        if current in came_from:
            continue
        came_from[current] = parent
        explored.append(current)
        if current == goal:
            break
        for dr, dc in PUSH_ORDER:
            nxt = (current[0] + dr, current[1] + dc)
            if grid.passable(nxt) and nxt not in came_from:
                stack.append((nxt, current))
    return make_result("DFS", grid, came_from, explored, started)