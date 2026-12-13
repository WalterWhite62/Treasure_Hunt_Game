import heapq
import itertools
from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result
from algorithms.heuristics import manhattan


def greedy(grid, heuristic=manhattan):
    """Greedy Best-First Search: priority = h(n) ONLY (no accumulated cost)."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("Greedy", started)
    start, goal = grid.start, grid.goal
    tie = itertools.count()
    frontier = [(heuristic(start, goal), next(tie), start)]
    came_from, closed, explored = {start: None}, set(), []
    while frontier:
        _, _, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        explored.append(current)
        if current == goal:
            break
        for nxt, _ in grid.neighbors(current):
            if nxt not in came_from:
                came_from[nxt] = current
                heapq.heappush(frontier, (heuristic(nxt, goal), next(tie), nxt))
    return make_result("Greedy", grid, came_from, explored, started)
