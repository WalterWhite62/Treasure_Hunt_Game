import random

import pygame

from config import COLORS, WIDTH, HEIGHT
from core.game_state import Campaign
from core.level import TOTAL_LEVELS
from core.scoring import breakdown
from ui.hud import Button
from utils.helpers import draw_text, draw_panel, draw_wrapped, fmt_time


class VictoryScene:
    """Level-complete screen, and (after level 5) the campaign completion screen."""

    def __init__(self, app, cfg, state, page="level"):
        self.app, self.cfg, self.state, self.page, self.t = app, cfg, state, page, 0.0
        self.bd = breakdown(state.par_cost, state.player_cost, state.hints_used)
        self.confetti = [[random.uniform(0, WIDTH), random.uniform(-HEIGHT, 0), random.uniform(40, 120),
                          random.choice([COLORS["gold"], COLORS["accent"], COLORS["good"], COLORS["path"]])]
                         for _ in range(80)]
        cx, y = WIDTH // 2, 640
        last = cfg.number >= TOTAL_LEVELS
        if page == "final":
            specs = [("REPLAY CAMPAIGN", self.replay_campaign), ("MAIN MENU", self.menu)]
        elif last:
            specs = [("VIEW FINAL RESULTS", self.show_final), ("REPLAY LEVEL", self.replay), ("MAIN MENU", self.menu)]
        else:
            specs = [("NEXT LEVEL  [N]", self.next_level), ("REPLAY LEVEL", self.replay), ("MAIN MENU", self.menu)]
        w, gap = 250, 16
        x0 = cx - (len(specs) * w + (len(specs) - 1) * gap) // 2
        self.buttons = [Button((x0 + i * (w + gap), y, w, 46), t, f, 20,
                               (30, 110, 160) if i == 0 else None) for i, (t, f) in enumerate(specs)]
        app.sound.play("win")

    # ---------- navigation ----------
    def next_level(self):
        from ui.game_screen import GameScene
        self.app.change_scene(GameScene(self.app, self.cfg.number + 1))

    def replay(self):
        from ui.game_screen import GameScene
        self.app.change_scene(GameScene(self.app, self.cfg.number))

    def show_final(self):
        self.app.change_scene(VictoryScene(self.app, self.cfg, self.state, "final"))

    def replay_campaign(self):
        from ui.game_screen import GameScene
        self.app.campaign = Campaign()
        self.app.change_scene(GameScene(self.app, 1))

    def menu(self):
        from ui.menu import MenuScene
        self.app.change_scene(MenuScene(self.app))

    # ---------- scene API ----------
    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_n and self.page == "level" \
                and self.cfg.number < TOTAL_LEVELS:
            self.next_level()
            return True
        return any(b.handle(ev) for b in self.buttons)

    def update(self, dt):
        self.t += dt
        for c in self.confetti:
            c[1] += c[2] * dt
            if c[1] > HEIGHT:
                c[0], c[1] = random.uniform(0, WIDTH), -10

    def draw(self, surf):
        surf.fill((20, 60, 40))
        for i in range(0, WIDTH, 64):
            for j in range(0, HEIGHT, 64):
                surf.blit(self.app.sprites.get(f"grass{(i // 64 + j // 64) % 4}", 64), (i, j))
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((8, 14, 26, 170))
        surf.blit(veil, (0, 0))
        for x, y, _, col in self.confetti:
            pygame.draw.rect(surf, col, (x, y, 6, 6))
        (self._final if self.page == "final" else self._level)(surf)
        for b in self.buttons:
            b.draw(surf)

    def _level(self, surf):
        bd, st = self.bd, self.state
        draw_text(surf, "LEVEL COMPLETE!", (WIDTH // 2, 50), 56, COLORS["gold"], "center")
        draw_text(surf, f"Level {self.cfg.number}: {self.cfg.title}", (WIDTH // 2, 100), 24, COLORS["text"], "center")
        draw_panel(surf, (140, 140, 480, 330), COLORS["panel"], COLORS["border"])
        draw_text(surf, "SCORE BREAKDOWN", (170, 155), 22, COLORS["accent"])
        rows = [("Your route cost", bd["player"]), ("Optimal (par) cost", bd["par"]),
                ("Efficiency", f"{bd['efficiency'] * 100:.1f}%"),
                ("Base score (1000 x eff.)", bd["base"]), (f"Hints used  ({st.hints_used} x 100)", f"-{bd['penalty']}"),
                ("Moves", st.moves), ("Time", fmt_time(st.elapsed_ms))]
        for i, (k, v) in enumerate(rows):
            draw_text(surf, k, (170, 195 + i * 30), 19, COLORS["muted"])
            draw_text(surf, str(v), (590, 195 + i * 30), 19, COLORS["text"], "topright")
        draw_text(surf, "LEVEL SCORE", (170, 420), 24, COLORS["gold"])
        draw_text(surf, str(bd["score"]), (590, 418), 34, COLORS["gold"], "topright")
        draw_panel(surf, (650, 140, 490, 330), COLORS["panel"], COLORS["border"])
        draw_text(surf, f"WHAT {self.cfg.algorithm} TAUGHT YOU", (670, 155), 22, COLORS["accent"])
        draw_wrapped(surf, self.cfg.lesson, (670, 195), 19, COLORS["text"], 450, 4)
        surf.blit(self.app.sprites.get("chest1", 96), (WIDTH // 2 - 48, 500))

    def _final(self, surf):
        c = self.app.campaign
        draw_text(surf, "CONGRATULATIONS, TREASURE HUNTER!", (WIDTH // 2, 46), 48, COLORS["gold"], "center")
        draw_text(surf, "You completed the whole campaign.", (WIDTH // 2, 92), 22, COLORS["text"], "center")
        draw_panel(surf, (110, 130, 420, 250), COLORS["panel"], COLORS["border"])
        stats = [("Total campaign score", c.total_score), ("Levels completed", f"{len(c.levels)} / {TOTAL_LEVELS}"),
                 ("Total player movement cost", c.total_cost), ("AI searches run", len(c.ai_runs))]
        for i, (k, v) in enumerate(stats):
            draw_text(surf, k, (130, 155 + i * 50), 19, COLORS["muted"])
            draw_text(surf, str(v), (510, 175 + i * 50), 26, COLORS["gold"], "topright")
        draw_panel(surf, (550, 130, 620, 250), COLORS["panel"], COLORS["border"])
        draw_text(surf, "AI PERFORMANCE SUMMARY (averages)", (570, 142), 18, COLORS["accent"])
        for label, x in (("Algorithm", 570), ("Runs", 760), ("Nodes", 860), ("Cost", 950), ("ms", 1040)):
            draw_text(surf, label, (x, 172), 16, COLORS["muted"])
        for i, (name, (runs, nodes, cost, ms)) in enumerate(c.ai_summary().items()):
            y = 198 + i * 28
            for text, x in ((name, 570), (str(runs), 760), (f"{nodes:.0f}", 860), (f"{cost:.1f}", 950),
                            (f"{ms:.2f}", 1040)):
                draw_text(surf, text, (x, y), 17, COLORS["text"])
        draw_panel(surf, (110, 400, 1060, 200), COLORS["panel"], COLORS["border"])
        draw_text(surf, "LEVEL RESULTS", (130, 412), 20, COLORS["accent"])
        for i, (n, v) in enumerate(sorted(c.levels.items())):
            x = 130 + i * 205
            draw_text(surf, f"Level {n}", (x, 450), 20, COLORS["gold"])
            draw_text(surf, f"Score {v['score']}", (x, 484), 17, COLORS["text"])
            draw_text(surf, f"Cost {v['cost']} / par {v['par']}", (x, 510), 15, COLORS["muted"])
            draw_text(surf, f"Hints {v['hints']}", (x, 534), 15, COLORS["muted"])
