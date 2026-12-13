from core.terrain import EMPTY, WALL, MUD, WATER, BRIDGE, TERRAIN_COST

DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left
_CHARS = {".": EMPTY, "#": WALL, "m": MUD, "w": WATER, "b": BRIDGE}


class Grid:
    """2D map. Positions are (row, col) tuples."""

    def __init__(self, rows, cols, start=(0, 0), goal=None):
        self.rows, self.cols = rows, cols
        self.start = start
        self.goal = goal if goal is not None else (rows - 1, cols - 1)
        self.cells = [[EMPTY] * cols for _ in range(rows)]

    @classmethod
    def from_strings(cls, lines, start=None, goal=None):
        """Build a grid from text: '.' grass, '#' wall, 'm' mud, 'w' water, 'b' bridge."""
        g = cls(len(lines), len(lines[0]), start or (0, 0), goal)
        for r, line in enumerate(lines):
            for c, ch in enumerate(line):
                g.cells[r][c] = _CHARS[ch]
        return g

    def in_bounds(self, pos):
        return 0 <= pos[0] < self.rows and 0 <= pos[1] < self.cols

    def terrain(self, pos):
        return self.cells[pos[0]][pos[1]]

    def passable(self, pos):
        return self.in_bounds(pos) and self.terrain(pos) != WALL

    def cost(self, pos):
        return TERRAIN_COST[self.terrain(pos)]

    def neighbors(self, pos):
        """Yield (neighbor, step_cost) for every walkable neighbour."""
        r, c = pos
        for dr, dc in DIRECTIONS:
            nxt = (r + dr, c + dc)
            if self.passable(nxt):
                yield nxt, self.cost(nxt)

    def path_cost(self, path):
        return sum(self.cost(p) for p in path[1:])
