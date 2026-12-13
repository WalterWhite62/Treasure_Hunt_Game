import heapq
import itertools
from time import perf_counter

from algorithms.base import make_result, endpoints_valid, failed_result


def dijkstra(grid, full_map=True):
    """Dijkstra's algorithm with distance + parent maps.
    full_map=True (default) settles EVERY reachable tile, as in the project report;
    full_map=False stops as soon as the goal is settled."""
    started = perf_counter()
    if not endpoints_valid(grid):
        return failed_result("Dijkstra", started)
    start, goal = grid.start, grid.goal
    tie = itertools.count()
    frontier = [(0, next(tie), start)]
    came_from, dist, settled, explored = {start: None}, {start: 0}, set(), []
    while frontier:
        d, _, current = heapq.heappop(frontier)
        if current in settled:
            continue
        settled.add(current)
        explored.append(current)
        if current == goal and not full_map:
            break
        for nxt, step in grid.neighbors(current):
            new_d = d + step
            if nxt not in dist or new_d < dist[nxt]:
                dist[nxt] = new_d
                came_from[nxt] = current
                heapq.heappush(frontier, (new_d, next(tie), nxt))
    return make_result("Dijkstra", grid, came_from, explored, started, distances=dist)
