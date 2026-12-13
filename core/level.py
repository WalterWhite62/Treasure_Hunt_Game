from dataclasses import dataclass


@dataclass(frozen=True)
class LevelConfig:
    number: int
    title: str
    size: int
    algorithm: str                 # primary guide AI
    style: str = "open"            # "open" (scattered obstacles) or "maze"
    wall_density: float = 0.0
    mud_density: float = 0.0
    water_density: float = 0.0
    river: bool = False            # a river with bridges across the map
    bridges: int = 0
    chamber: int = 0               # size of the open treasure chamber
    loop_chance: float = 0.08      # extra openings in mazes (more routes)
    extra: tuple = ()              # extra algorithms featured on this level
    briefing: str = ""
    lesson: str = ""


LEVELS = [
    LevelConfig(1, "THE TRAINING GROUNDS", 8, "BFS", "open", wall_density=0.14,
                briefing="Every step costs 1. BFS explores in rings and finds the fewest steps.",
                lesson="BFS expands nodes level by level using a FIFO queue. On a uniform-cost "
                       "map the first time it reaches the treasure is the shortest route in steps."),
    LevelConfig(2, "THE WOODLAND LABYRINTH", 11, "DFS", "maze", loop_chance=0.05,
                briefing="A fence maze. DFS dives down a corridor, then backtracks at dead ends.",
                lesson="DFS uses a LIFO stack: it goes as deep as possible before backtracking. "
                       "It finds a path if one exists, but not necessarily the best one."),
    LevelConfig(3, "THE SWAMP CROSSING", 13, "UCS", "open", wall_density=0.07, mud_density=0.12,
                water_density=0.05, river=True, bridges=2,
                briefing="Mud costs 3, water 5, bridges 1. The fewest steps is no longer the cheapest.",
                lesson="UCS always expands the node with the lowest accumulated cost g(n), so it "
                       "returns the cheapest route even when it is longer in steps."),
    LevelConfig(4, "THE FORGOTTEN FORTRESS", 16, "Dijkstra", "maze", mud_density=0.12,
                water_density=0.08, loop_chance=0.10, extra=("Greedy",),
                briefing="Dijkstra maps the cheapest cost to every tile. Greedy only chases the treasure.",
                lesson="Dijkstra is cost-based and optimal. Greedy Best-First uses only the "
                       "heuristic h(n): fast, but it can pick a much more expensive route."),
    LevelConfig(5, "THE DRAGON'S CITADEL", 21, "A*", "maze", mud_density=0.12,
                water_density=0.08, chamber=3, loop_chance=0.12,
                extra=("BFS", "DFS", "UCS", "Dijkstra", "Greedy"),
                briefing="The final challenge. A* balances cost so far with distance still to go.",
                lesson="A* ranks nodes by f(n) = g(n) + h(n). With an admissible Manhattan "
                       "heuristic it is optimal while expanding far fewer nodes than UCS."),
]

TOTAL_LEVELS = len(LEVELS)


def get_level(number):
    if not 1 <= number <= TOTAL_LEVELS:
        raise ValueError(f"level must be 1..{TOTAL_LEVELS}")
    return LEVELS[number - 1]
