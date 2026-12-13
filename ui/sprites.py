"""Original pixel-art sprites drawn in code at 16x16 and scaled up with
nearest-neighbour filtering, so no image files are needed."""
import random

import pygame
from pygame import Surface, SRCALPHA

T = 16
OUT = (27, 27, 47)
SKIN, HAT, HATD = (241, 194, 125), (205, 150, 62), (140, 95, 35)
SHIRT, PANTS, BOOT = (52, 120, 220), (90, 60, 35), (60, 40, 25)
WOOD, WOODL, WOODD = (168, 116, 58), (201, 154, 91), (110, 74, 34)


def _surf():
    return Surface((T, T), SRCALPHA)


def _outline(s, color=OUT):
    mask, out = pygame.mask.from_surface(s), s.copy()
    for x in range(T):
        for y in range(T):
            if not mask.get_at((x, y)):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < T and 0 <= ny < T and mask.get_at((nx, ny)):
                        out.set_at((x, y), color)
                        break
    return out


def grass(variant):
    s, rng = _surf(), random.Random(variant * 17 + 3)
    s.fill((96, 170, 80))
    for _ in range(16):
        s.set_at((rng.randrange(T), rng.randrange(T)), rng.choice([(112, 190, 92), (82, 150, 68)]))
    for _ in range(2):
        x, y = rng.randrange(1, T - 1), rng.randrange(2, T)
        for p in ((x, y), (x - 1, y - 1), (x + 1, y - 1)):
            s.set_at(p, (66, 132, 58))
    return s


def mud():
    s, rng = _surf(), random.Random(5)
    s.fill((139, 90, 43))
    for _ in range(10):
        x, y = rng.randrange(T - 3), rng.randrange(T - 2)
        pygame.draw.rect(s, (110, 70, 30), (x, y, 3, 2))
    for _ in range(8):
        s.set_at((rng.randrange(T), rng.randrange(T)), (170, 120, 66))
    return s


def water(frame):
    s = _surf()
    s.fill((37, 99, 235))
    for i, y in enumerate((2, 7, 12)):
        x = (frame * 3 + i * 5) % 13
        pygame.draw.rect(s, (110, 170, 250), (x, y, 4, 1))
        pygame.draw.rect(s, (29, 78, 190), ((x + 7) % 13, y + 2, 3, 1))
    return s


def bridge():
    s = water(0)
    for x in range(0, T, 4):
        pygame.draw.rect(s, WOODL, (x, 2, 3, 12))
        pygame.draw.rect(s, WOODD, (x + 3, 2, 1, 12))
    pygame.draw.rect(s, WOODD, (0, 2, T, 1))
    pygame.draw.rect(s, WOODD, (0, 13, T, 1))
    return s


def cobble():
    s = _surf()
    s.fill((222, 198, 140))
    for i in range(0, T, 8):
        pygame.draw.line(s, (176, 146, 92), (0, i), (T, i))
        pygame.draw.line(s, (176, 146, 92), (i + (4 if i else 0), 0), (i + (4 if i else 0), T))
    return s


def fence(mask):                      # bits: 1=N 2=E 4=S 8=W
    s = _surf()
    if mask & 2:
        for y in (5, 9):
            s.fill(WOOD, (8, y, 8, 2)); s.fill(WOODL, (8, y, 8, 1))
    if mask & 8:
        for y in (5, 9):
            s.fill(WOOD, (0, y, 8, 2)); s.fill(WOODL, (0, y, 8, 1))
    if mask & 1:
        s.fill(WOOD, (7, 0, 2, 8)); s.fill(WOODL, (7, 0, 1, 8))
    if mask & 4:
        s.fill(WOOD, (7, 8, 2, 8)); s.fill(WOODL, (7, 8, 1, 8))
    s.fill(WOOD, (5, 3, 6, 11)); s.fill(WOODL, (5, 3, 2, 11)); s.fill(WOODD, (10, 3, 1, 11))
    s.fill(WOODL, (5, 3, 6, 1))
    return _outline(s)


def tree():
    s = _surf()
    s.fill((110, 70, 35), (7, 10, 2, 5))
    pygame.draw.circle(s, (38, 120, 50), (8, 7), 7)
    pygame.draw.circle(s, (56, 156, 66), (7, 6), 5)
    pygame.draw.circle(s, (96, 196, 96), (6, 5), 2)
    return _outline(s)


def rock():
    s = _surf()
    pygame.draw.ellipse(s, (120, 124, 134), (1, 5, 14, 10))
    pygame.draw.ellipse(s, (156, 160, 170), (3, 6, 7, 5))
    pygame.draw.ellipse(s, (92, 96, 106), (7, 11, 7, 3))
    return _outline(s)


def bush():
    s = _surf()
    pygame.draw.ellipse(s, (44, 130, 58), (2, 8, 12, 7))
    pygame.draw.ellipse(s, (70, 170, 80), (3, 7, 7, 5))
    s.set_at((11, 10), (230, 80, 100))
    s.set_at((6, 9), (230, 80, 100))
    return _outline(s)


def flower():
    s = _surf()
    for (x, y), c in zip(((4, 5), (10, 9), (7, 12)), ((250, 240, 120), (255, 150, 190), (255, 255, 255))):
        s.fill(c, (x, y, 2, 2)); s.set_at((x, y + 2), (50, 120, 50))
    return s


def chest(opened):
    s = _surf()
    s.fill((150, 96, 40), (2, 8, 12, 6))
    s.fill((190, 128, 56), (2, 8, 12, 2))
    s.fill((251, 191, 36), (7, 8, 2, 6)); s.fill((110, 70, 20), (7, 10, 2, 2))
    if opened:
        s.fill((60, 30, 10), (3, 8, 10, 2))
        for x, y in ((4, 6), (7, 5), (10, 6), (6, 7), (9, 7)):
            s.fill((255, 220, 60), (x, y, 2, 2))
        s.fill((170, 112, 48), (2, 1, 12, 3)); s.fill((251, 191, 36), (7, 1, 2, 3))
    else:
        s.fill((170, 112, 48), (2, 4, 12, 5)); s.fill((251, 191, 36), (7, 4, 2, 5))
        s.fill((210, 150, 70), (2, 4, 12, 1))
    return _outline(s)


def flag():
    s = _surf()
    s.fill((120, 80, 40), (4, 2, 1, 12))
    pygame.draw.polygon(s, (34, 197, 94), [(5, 2), (13, 5), (5, 8)])
    s.fill((60, 40, 25), (3, 13, 4, 1))
    return _outline(s)


def player(direction, frame):
    s, f = _surf(), None
    f = s.fill
    ll, rl = (2 if frame == 1 else 3), (2 if frame == 2 else 3)
    if direction in ("down", "up"):
        f(PANTS, (5, 11, 2, ll)); f(PANTS, (9, 11, 2, rl))
        f(BOOT, (5, 10 + ll, 2, 1)); f(BOOT, (9, 10 + rl, 2, 1))
        f(SHIRT, (4, 7, 8, 5)); f(SKIN, (3, 8, 1, 3)); f(SKIN, (12, 8, 1, 3))
        f(SKIN, (5, 3, 6, 4))
        if direction == "down":
            f((40, 30, 30), (6, 5, 1, 2)); f((40, 30, 30), (9, 5, 1, 2))
        else:
            f((120, 80, 40), (5, 3, 6, 4))
        f(HAT, (5, 0, 6, 3)); f(HATD, (3, 3, 10, 1)); f(HAT, (4, 2, 8, 1))
    else:
        f(PANTS, (6, 11, 2, ll)); f(PANTS, (8, 11, 2, rl))
        f(BOOT, (6, 10 + ll, 3, 1)); f(BOOT, (8, 10 + rl, 3, 1))
        f(SHIRT, (5, 7, 6, 5)); f(SKIN, (7, 8, 2, 3))
        f(SKIN, (5, 3, 6, 4)); f((40, 30, 30), (9, 5, 1, 2))
        f(HAT, (5, 0, 6, 3)); f(HATD, (4, 3, 9, 1)); f(HAT, (4, 2, 8, 1))
    return _outline(s)


class SpriteBook:
    """Builds every sprite once; get(name, cell) returns a cached scaled copy."""

    def __init__(self):
        b = {f"grass{i}": grass(i) for i in range(4)}
        b.update(mud=mud(), water0=water(0), water1=water(1), bridge=bridge(), cobble=cobble(),
                 tree=tree(), rock=rock(), bush=bush(), flower=flower(),
                 chest0=chest(False), chest1=chest(True), flag=flag())
        b.update({f"fence{m}": fence(m) for m in range(16)})
        for d in ("down", "up", "right"):
            for fr in range(3):
                b[f"player_{d}_{fr}"] = player(d, fr)
        for fr in range(3):
            b[f"player_left_{fr}"] = pygame.transform.flip(b[f"player_right_{fr}"], True, False)
        self.base, self.cache = b, {}

    def get(self, name, cell):
        key = (name, cell)
        if key not in self.cache:
            self.cache[key] = pygame.transform.scale(self.base[name], (cell, cell))
        return self.cache[key]
