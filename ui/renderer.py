import math

import pygame

from config import COLORS, BOARD_AREA, MAX_CELL
from core.terrain import EMPTY, WALL, MUD, WATER, BRIDGE
from utils.colors import lerp_color


def wall_kind(style, r, c):
    """Which obstacle a wall tile is drawn as (deterministic per tile)."""
    h = (r * 73856093 ^ c * 19349663) % 100
    if style == "maze":
        return "fence" if h < 82 else ("tree" if h < 93 else "rock")
    return "fence" if h < 35 else ("tree" if h < 75 else "rock")


class Renderer:
    """Draws the board once, then only blits overlays and moving things."""

    def __init__(self, book, area=BOARD_AREA):
        self.book, self.area = book, pygame.Rect(area)

    # ---------- setup ----------
    def setup(self, grid, cfg):
        self.grid, self.cfg = grid, cfg
        self.cell = max(8, min(MAX_CELL, self.area.w // grid.cols, self.area.h // grid.rows))
        self.w, self.h = grid.cols * self.cell, grid.rows * self.cell
        self.origin = (self.area.x + (self.area.w - self.w) // 2,
                       self.area.y + (self.area.h - self.h) // 2)
        self.board = pygame.Surface((self.w, self.h))
        self.overlay = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        self.water_tiles = []
        for r in range(grid.rows):
            for c in range(grid.cols):
                self._tile(r, c)

    def _in_chamber(self, r, c):
        n, ch = self.grid.rows, self.cfg.chamber
        return ch and r >= n - ch and c >= n - ch

    def _is_fence(self, r, c):
        return (self.grid.in_bounds((r, c)) and self.grid.cells[r][c] == WALL
                and wall_kind(self.cfg.style, r, c) == "fence")

    def _tile(self, r, c):
        g, cell, b = self.grid, self.cell, self.book
        t, pos = g.cells[r][c], (c * self.cell, r * self.cell)
        h = (r * 31 + c * 17) % 100
        land = "cobble" if self._in_chamber(r, c) else f"grass{(r * 3 + c * 7) % 4}"
        if t == WATER:
            self.water_tiles.append((r, c))
            name = "water0"
        elif t == MUD:
            name = "mud"
        elif t == BRIDGE:
            name = "bridge"
        else:
            name = land
        self.board.blit(b.get(name, cell), pos)
        if t == WALL:
            self.board.blit(b.get(land, cell), pos)
            kind = wall_kind(self.cfg.style, r, c)
            if kind == "fence":
                mask = (self._is_fence(r - 1, c) * 1 + self._is_fence(r, c + 1) * 2
                        + self._is_fence(r + 1, c) * 4 + self._is_fence(r, c - 1) * 8)
                kind = f"fence{mask}"
            self.board.blit(b.get(kind, cell), pos)
        elif t == EMPTY and (r, c) not in (g.start, g.goal) and not self._in_chamber(r, c):
            if h < 7:
                self.board.blit(b.get("flower", cell), pos)
            elif h < 12:
                self.board.blit(b.get("bush", cell), pos)

    # ---------- overlays ----------
    def _rect(self, pos, rgba, inset=0):
        r, c = pos
        pygame.draw.rect(self.overlay, rgba, (c * self.cell + inset, r * self.cell + inset,
                                              self.cell - 2 * inset, self.cell - 2 * inset))

    def paint_explored(self, pos, t):
        self._rect(pos, (*lerp_color(COLORS["explore_a"], COLORS["explore_b"], t), 150))

    def paint_path(self, pos):
        self._rect(pos, (*COLORS["path"], 235), inset=max(1, self.cell // 8))

    def clear_overlay(self):
        self.overlay.fill((0, 0, 0, 0))

    # ---------- geometry ----------
    def tile_xy(self, fpos):
        return (self.origin[0] + fpos[1] * self.cell, self.origin[1] + fpos[0] * self.cell)

    # ---------- drawing ----------
    def draw(self, surf, t, player=None, chest_open=False):
        ox, oy, cell, b = *self.origin, self.cell, self.book
        pygame.draw.rect(surf, (8, 12, 22), (ox - 6, oy - 6, self.w + 12, self.h + 12))
        pygame.draw.rect(surf, (110, 74, 34), (ox - 6, oy - 6, self.w + 12, self.h + 12), 4)
        surf.blit(self.board, (ox, oy))
        wf = b.get(f"water{int(t * 2) % 2}", cell)
        for r, c in self.water_tiles:
            surf.blit(wf, (ox + c * cell, oy + r * cell))
        surf.blit(self.overlay, (ox, oy))
        sx, sy = self.tile_xy(self.grid.start)
        surf.blit(b.get("flag", cell), (sx, sy))
        gx, gy = self.tile_xy(self.grid.goal)
        bob = int(math.sin(t * 4) * cell * 0.04)
        surf.blit(b.get("chest1" if chest_open else "chest0", cell), (gx, gy + bob))
        for i in range(4):                                  # sparkles around the treasure
            a = t * 2 + i * math.pi / 2
            sp = (gx + cell / 2 + math.cos(a) * cell * 0.5, gy + cell / 2 + math.sin(a) * cell * 0.5)
            pygame.draw.rect(surf, COLORS["gold"], (sp[0] - 2, sp[1] - 2, 4, 4))
        if player:
            fpos, facing, frame = player
            px, py = self.tile_xy(fpos)
            surf.blit(b.get(f"player_{facing}_{frame}", cell), (px, py))
