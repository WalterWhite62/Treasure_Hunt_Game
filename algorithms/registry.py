from algorithms.bfs import bfs
from algorithms.dfs import dfs
from algorithms.ucs import ucs
from algorithms.dijkstra import dijkstra
from algorithms.greedy import greedy
from algorithms.astar import astar

ALGORITHM_ORDER = ["BFS", "DFS", "UCS", "Dijkstra", "Greedy", "A*"]

ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs,
              "Dijkstra": dijkstra, "Greedy": greedy, "A*": astar}

ALGORITHM_INFO = {
    "BFS": "FIFO queue, explores in rings. Fewest steps; ignores terrain cost.",
    "DFS": "LIFO stack, dives deep then backtracks. Finds a path, not the best.",
    "UCS": "Expands the cheapest-so-far node g(n). Optimal on weighted terrain.",
    "Dijkstra": "Like UCS but maps the cheapest cost to every tile.",
    "Greedy": "Uses only h(n), the distance to the treasure. Fast, may be costly.",
    "A*": "f(n) = g(n) + h(n). Optimal and usually explores far fewer tiles.",
}

ALGORITHM_COLORS = {"BFS": (56, 189, 248), "DFS": (244, 114, 182), "UCS": (129, 140, 248),
                    "Dijkstra": (168, 85, 247), "Greedy": (251, 146, 60), "A*": (251, 191, 36)}


def run_algorithm(name, grid):
    return ALGORITHMS[name](grid)


def run_all(grid):
    """Run every algorithm on the SAME grid. Returns {name: SearchResult}."""
    return {name: ALGORITHMS[name](grid) for name in ALGORITHM_ORDER}
