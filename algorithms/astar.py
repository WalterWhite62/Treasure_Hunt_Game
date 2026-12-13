import heapq
import itertools
from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result
from algorithms.heuristics import manhattan


def astar(grid, heuristic=manhattan):
    """A*: f(n) = g(n) + h(n). Optimal with an admissible heuristic."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("A*", started)
    start, goal = grid.start, grid.goal
    tie = itertools.count()
    frontier = [(heuristic(start, goal), next(tie), 0, start)]
    came_from, best_cost, closed, explored = {start: None}, {start: 0}, set(), []
    while frontier:
        _, _, g, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        explored.append(current)
        if current == goal:
            break
        for nxt, step in grid.neighbors(current):
            new_g = g + step
            if nxt not in best_cost or new_g < best_cost[nxt]:
                best_cost[nxt] = new_g
                came_from[nxt] = current
                heapq.heappush(frontier, (new_g + heuristic(nxt, goal), next(tie), new_g, nxt))
    return make_result("A*", grid, came_from, explored, started)
