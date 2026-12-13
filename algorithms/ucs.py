import heapq
import itertools
from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result


def ucs(grid):
    """Uniform Cost Search: expands the node with the lowest cost so far g(n)."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("UCS", started)
    start, goal = grid.start, grid.goal
    tie = itertools.count()                      # tie-breaker: the heap never compares tuples
    frontier = [(0, next(tie), start)]
    came_from, best_cost, closed, explored = {start: None}, {start: 0}, set(), []
    while frontier:
        cost, _, current = heapq.heappop(frontier)
        if current in closed:
            continue
        closed.add(current)
        explored.append(current)
        if current == goal:
            break
        for nxt, step in grid.neighbors(current):
            new_cost = cost + step
            if nxt not in best_cost or new_cost < best_cost[nxt]:
                best_cost[nxt] = new_cost
                came_from[nxt] = current
                heapq.heappush(frontier, (new_cost, next(tie), nxt))
    return make_result("UCS", grid, came_from, explored, started)
