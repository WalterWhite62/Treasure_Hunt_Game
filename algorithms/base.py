from dataclasses import dataclass, field
from time import perf_counter


@dataclass
class SearchResult:
    """Standard result returned by every algorithm."""
    algorithm_name: str
    success: bool
    path: list                      # start -> goal ([] on failure)
    explored_nodes: list            # nodes in the order they were expanded
    total_cost: int                 # terrain cost of the path (entering each tile)
    execution_time_ms: float
    distances: dict = field(default_factory=dict)   # filled by Dijkstra only

    @property
    def nodes_expanded(self):
        return len(self.explored_nodes)

    @property
    def path_length(self):
        return max(0, len(self.path) - 1)


def reconstruct_path(came_from, goal):
    """Follow parent links from the goal back to the start."""
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path


def endpoints_valid(grid):
    return grid.passable(grid.start) and grid.passable(grid.goal)


def failed_result(name, started, explored=()):
    return SearchResult(name, False, [], list(explored), 0, (perf_counter() - started) * 1000)


def make_result(name, grid, came_from, explored, started, distances=None):
    found = grid.goal in came_from
    path = reconstruct_path(came_from, grid.goal) if found else []
    return SearchResult(name, found, path, explored, grid.path_cost(path) if found else 0,
                        (perf_counter() - started) * 1000, distances or {})