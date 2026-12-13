import random

from config import MAP_ATTEMPTS
from core.grid import Grid
from generation.map_generator import generate_map
from generation.solvability import is_solvable


def build_grid(cfg, seed=None):
    """Generate a random map for the level. Every returned map is solvable."""
    rng = random.Random(seed)
    for _ in range(MAP_ATTEMPTS):
        grid = generate_map(cfg, rng)
        if is_solvable(grid):
            return grid
    return fallback_grid(cfg)


def fallback_grid(cfg):
    """Safe map used only if generation keeps failing: open grass."""
    return Grid(cfg.size, cfg.size, (0, 0), (cfg.size - 1, cfg.size - 1))
