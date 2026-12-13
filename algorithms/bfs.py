from collections import deque
from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result


def bfs(grid):
    """Breadth-First Search (FIFO queue). Fewest STEPS; ignores terrain cost."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("BFS", started)
    start, goal = grid.start, grid.goal
    frontier, came_from, explored = deque([start]), {start: None}, []
    while frontier:
        current = frontier.popleft()
        explored.append(current)
        if current == goal:
            break
        for nxt, _ in grid.neighbors(current):
            if nxt not in came_from:
                came_from[nxt] = current
                frontier.append(nxt)
    return make_result("BFS", grid, came_from, explored, started)
