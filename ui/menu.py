import math

import pygame

from config import COLORS, WIDTH, HEIGHT, AUTHOR
from core.game_state import Campaign
from core.level import LEVELS
from ui.hud import Button, Slider
from utils.helpers import draw_text, draw_panel, draw_wrapped

HOW_TO = [
    ("GOAL", "Walk the explorer from the flag (top-left) to the treasure chest (bottom-right)."),
    ("MOVE", "Arrow keys or WASD. Fences, trees and rocks block you. Every tile you enter costs "
             "movement: grass 1, bridge 1, mud 3, water 5."),
    ("AI", "SPACE runs the selected search and animates it: cyan to purple = order explored, "
           "orange = final path. ENTER makes the explorer walk the AI's path."),
    ("KEYS", "TAB or 1-6 pick an algorithm. P pause, X skip, R restart, C laboratory, N next level, "
             "M mute, F11 fullscreen, ESC menu."),
    ("SCORE", "Score = 1000 x (par cost / your cost) - 100 per AI algorithm used. Par is the optimal "
              "cost found by A*. Cheaper routes score higher; hints cost points."),
]


class MenuScene:
    def __init__(self, app, page="main"):
        self.app, self.page, self.t = app, page, 0.0
        cx = WIDTH // 2
        names = [("PLAY GAME", self.play), ("LEVEL SELECTION", lambda: self.go("levels")),
                 ("ALGORITHM LABORATORY", self.lab), ("HOW TO PLAY", lambda: self.go("howto")),
                 ("CREDITS", lambda: self.go("credits")), ("EXIT", self.quit)]
        self.main_buttons = [Button((cx - 190, 270 + i * 58, 380, 48), t, f, 24,
                                    (30, 110, 160) if i == 0 else None) for i, (t, f) in enumerate(names)]
        self.back_btn = Button((cx - 100, 640, 200, 44), "BACK", lambda: self.go("main"), 22)
        self.level_buttons = [Button((60 + i * 232, 200, 216, 320), "", (lambda n=i + 1: self.start(n)), 20)
                              for i in range(len(LEVELS))]
        self.mute = Button((20, HEIGHT - 54, 110, 34), "MUTE", self.toggle_mute, 16)
        self.volume = Slider((150, HEIGHT - 45, 140, 16), 0, 1, app.sound.volume, app.sound.set_volume)

    # ---------- actions ----------
    def go(self, page):
        self.page = page

    def play(self):
        self.start(1)

    def start(self, n):
        from ui.game_screen import GameScene
        self.app.campaign = Campaign()
        self.app.change_scene(GameScene(self.app, n))

    def lab(self):
        from ui.comparison_screen import ComparisonScene
        self.app.change_scene(ComparisonScene(self.app, 1))

    def quit(self):
        self.app.running = False

    def toggle_mute(self):
        self.app.sound.toggle_mute()

    # ---------- scene API ----------
    def _buttons(self):
        base = {"main": self.main_buttons, "levels": self.level_buttons + [self.back_btn],
                "howto": [self.back_btn], "credits": [self.back_btn]}[self.page]
        return base + [self.mute, self.volume]

    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE and self.page != "main":
            self.go("main")
            return True
        return any(w.handle(ev) for w in self._buttons())

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        sp = self.app.sprites
        for i in range(0, WIDTH, 64):
            for j in range(0, HEIGHT, 64):
                surf.blit(sp.get(f"grass{(i // 64 * 3 + j // 64 * 5) % 4}", 64), (i, j))
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((6, 24, 16, 110))
        surf.blit(veil, (0, 0))
        for x, y, name in ((60, 120, "tree"), (130, 560, "tree"), (1150, 110, "tree"), (1080, 580, "tree"),
                           (200, 200, "rock"), (1010, 190, "rock"), (90, 440, "bush"), (1160, 440, "bush")):
            surf.blit(sp.get(name, 96), (x, y))
        getattr(self, "_" + self.page)(surf)
        self.mute.text = "UNMUTE" if self.app.sound.muted else "MUTE"
        draw_text(surf, "VOL", (296, HEIGHT - 52), 14, COLORS["muted"])
        for w in (self.mute, self.volume):
            w.draw(surf)

    def _title(self, surf, text="TREASURE HUNT AI", y=70):
        bob = math.sin(self.t * 2) * 4
        draw_text(surf, text, (WIDTH // 2 + 4, y + bob + 4), 84, (10, 14, 22), "midtop", False)
        draw_text(surf, text, (WIDTH // 2, y + bob), 84, COLORS["gold"], "midtop", False)

    def _main(self, surf):
        self._title(surf)
        draw_text(surf, "A classical AI search adventure", (WIDTH // 2, 170), 26, COLORS["text"], "midtop")
        for b in self.main_buttons:
            b.draw(surf)
        sp = self.app.sprites
        x = 340 + (self.t * 60) % 700
        surf.blit(sp.get(f"player_right_{1 + int(self.t * 8) % 2}", 64), (x, 650))
        surf.blit(sp.get("chest1" if int(self.t * 2) % 2 else "chest0", 64), (1100, 650))

    def _levels(self, surf):
        self._title(surf, "SELECT LEVEL", 40)
        for i, (cfg, b) in enumerate(zip(LEVELS, self.level_buttons)):
            b.draw(surf)
            x = b.rect.x + 12
            draw_text(surf, f"LEVEL {cfg.number}", (b.rect.centerx, b.rect.y + 14), 26, COLORS["gold"], "midtop")
            draw_wrapped(surf, cfg.title, (x, b.rect.y + 58), 18, COLORS["text"], 190, 2)
            draw_text(surf, f"{cfg.size} x {cfg.size}", (x, b.rect.y + 150), 20, COLORS["muted"])
            draw_text(surf, cfg.algorithm, (x, b.rect.y + 182), 30, COLORS["accent"])
            if cfg.extra:
                draw_wrapped(surf, "+ " + ", ".join(cfg.extra), (x, b.rect.y + 226), 15, COLORS["muted"], 190, 2)
        self.back_btn.draw(surf)

    def _howto(self, surf):
        self._title(surf, "HOW TO PLAY", 40)
        draw_panel(surf, (140, 170, 1000, 440), COLORS["panel"], COLORS["border"])
        y = 190
        for head, body in HOW_TO:
            draw_text(surf, head, (170, y), 22, COLORS["gold"])
            y = draw_wrapped(surf, body, (300, y), 20, COLORS["text"], 810, 3) + 18
        self.back_btn.draw(surf)

    def _credits(self, surf):
        self._title(surf, "CREDITS", 40)
        draw_panel(surf, (240, 180, 800, 400), COLORS["panel"], COLORS["border"])
        lines = [("Treasure Hunt AI", COLORS["gold"], 30), ("Introduction to Artificial Intelligence project", COLORS["text"], 22),
                 (f"Developed by {AUTHOR}", COLORS["text"], 22), ("", COLORS["text"], 10),
                 ("All pixel art is original and drawn in code.", COLORS["muted"], 20),
                 ("Sound effects and music are synthesised at runtime.", COLORS["muted"], 20),
                 ("Built with Python, Pygame, NumPy and Matplotlib.", COLORS["muted"], 20),
                 ("No external assets are used, so no attribution is required.", COLORS["muted"], 20)]
        y = 210
        for text, col, size in lines:
            draw_text(surf, text, (WIDTH // 2, y), size, col, "midtop")
            y += size + 16
        self.back_btn.draw(surf)
