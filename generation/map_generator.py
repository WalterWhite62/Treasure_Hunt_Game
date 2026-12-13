from core.grid import Grid
from core.terrain import EMPTY, WALL, MUD, WATER, BRIDGE
from generation.maze_generator import carve_maze


def generate_map(cfg, rng):
    """Build one random (not yet verified) map for a level config."""
    n = cfg.size
    grid = Grid(n, n, (0, 0), (n - 1, n - 1))
    protected = {grid.start, grid.goal}

    if cfg.style == "maze":
        carve_maze(grid, rng, cfg.loop_chance)
        _blobs(grid, MUD, cfg.mud_density, rng, protected)
        _blobs(grid, WATER, cfg.water_density, rng, protected)
    else:
        if cfg.river:
            _river(grid, rng, cfg.bridges)
        _blobs(grid, MUD, cfg.mud_density, rng, protected)
        _blobs(grid, WATER, cfg.water_density, rng, protected)
        _walls(grid, cfg.wall_density, rng, protected)

    if cfg.chamber:
        for r in range(n - cfg.chamber, n):
            for c in range(n - cfg.chamber, n):
                grid.cells[r][c] = EMPTY
    for r, c in protected:
        grid.cells[r][c] = EMPTY
    return grid


def _blobs(grid, terrain, fraction, rng, protected):
    """Diamond-shaped patches so mud and water look like real terrain.
    Only grass tiles are painted, so walls and bridges stay intact."""
    target, painted, tries = int(grid.rows * grid.cols * fraction), 0, 0
    while painted < target and tries < 500:
        tries += 1
        cr, cc, rad = rng.randrange(grid.rows), rng.randrange(grid.cols), rng.randint(1, 2)
        for r in range(cr - rad, cr + rad + 1):
            for c in range(cc - rad, cc + rad + 1):
                if (abs(r - cr) + abs(c - cc) <= rad and grid.in_bounds((r, c))
                        and (r, c) not in protected and grid.cells[r][c] == EMPTY):
                    grid.cells[r][c] = terrain
                    painted += 1


def _walls(grid, density, rng, protected):
    for r in range(grid.rows):
        for c in range(grid.cols):
            if (r, c) not in protected and grid.cells[r][c] == EMPTY and rng.random() < density:
                grid.cells[r][c] = WALL


def _river(grid, rng, bridges):
    """A meandering 2-tile-wide river between start and goal, crossed by bridges."""
    n = grid.cols
    col, spans = rng.randint(n // 3, n - n // 3 - 1), []
    for r in range(grid.rows):
        spans.append((col, col + 1))
        grid.cells[r][col] = grid.cells[r][col + 1] = WATER
        col = max(2, min(n - 3, col + rng.choice((-1, 0, 0, 1))))
    for r in rng.sample(range(1, grid.rows - 1), min(bridges, grid.rows - 2)):
        for c in spans[r]:
            grid.cells[r][c] = BRIDGE
