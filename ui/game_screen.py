import math
import random

import pygame

from config import COLORS, WIDTH, HEIGHT, BOARD_AREA
from algorithms.registry import ALGORITHM_ORDER, run_algorithm
from core.game_state import GameState
from core.level import get_level
from core.level_builder import build_grid
from ui.animator import SearchAnimator, Mover
from ui.hud import HUD
from ui.renderer import Renderer
from utils.helpers import draw_text, draw_panel

DIRS = {(-1, 0): "up", (1, 0): "down", (0, -1): "left", (0, 1): "right"}


class GameScene:
    def __init__(self, app, level_number):
        self.app, self.cfg = app, get_level(level_number)
        self.grid = build_grid(self.cfg)
        par = run_algorithm("A*", self.grid).total_cost          # optimal reference cost
        self.state = GameState(self.cfg, self.grid, par)
        self.renderer = Renderer(app.sprites)
        self.renderer.setup(self.grid, self.cfg)
        self.mover = Mover(self.grid.start)
        self.hud = HUD(self)
        self.algo, self.results, self.current = self.cfg.algorithm, {}, None
        self.anim, self.speed, self.paused = None, 1.0, False
        self.walk_path, self.walk_i, self.walk_after_anim = None, 0, False
        self.pending_win, self.win_t, self.finished = False, None, False
        self.particles, self.time = [], 0.0
        self.message = self.cfg.briefing
        self.bg = self._background()

    def _background(self):
        bg, rng = pygame.Surface((WIDTH, HEIGHT)), random.Random(4)
        for x in range(0, WIDTH, 64):
            for y in range(0, HEIGHT, 64):
                bg.blit(self.app.sprites.get(f"grass{rng.randrange(4)}", 64), (x, y))
        dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dark.fill((0, 20, 10, 90))
        bg.blit(dark, (0, 0))
        return bg

    # ---------- actions ----------
    def set_speed(self, v):
        self.speed = v
        if self.anim:
            self.anim.speed = v

    def cycle_algo(self, d):
        i = (ALGORITHM_ORDER.index(self.algo) + d) % len(ALGORITHM_ORDER)
        self.algo = ALGORITHM_ORDER[i]

    def run_ai(self):
        if self.state.won or self.win_t is not None:
            return
        res = self.results.get(self.algo)
        if res is None:                                  # first run of this algorithm = 1 hint
            res = self.results[self.algo] = run_algorithm(self.algo, self.grid)
            self.state.register_hint(self.algo)
            self.app.campaign.record_ai(res)
        self.current = res
        self.renderer.clear_overlay()
        self.anim = SearchAnimator(res, self._on_explore, self.renderer.paint_path, self._on_anim_done)
        self.anim.speed, self.anim.paused = self.speed, self.paused
        self.app.sound.play("run")
        self.message = f"{res.algorithm_name} is searching..."

    def _on_explore(self, pos, i, total):
        self.renderer.paint_explored(pos, i / total)

    def _on_anim_done(self):
        r = self.current
        self.message = (f"{r.algorithm_name}: {r.nodes_expanded} nodes expanded, path cost "
                        f"{r.total_cost}, {r.path_length} steps, {r.execution_time_ms:.2f} ms."
                        if r.success else f"{r.algorithm_name}: no path exists!")
        if self.walk_after_anim:
            self.walk_after_anim = False
            self.auto_walk()

    def reset_viz(self):
        self.anim, self.current = None, None
        self.walk_path = None
        self.renderer.clear_overlay()
        self.message = "Visualisation cleared."

    def skip(self):
        if self.anim and self.anim.active:
            self.anim.skip()

    def toggle_pause(self):
        self.paused = not self.paused

    def auto_walk(self):
        if self.state.won or self.win_t is not None:
            return
        res = self.results.get(self.algo)
        if res is None or self.current is not res:
            self.walk_after_anim = True
            self.run_ai()
            return
        if self.anim and self.anim.active:
            self.anim.skip()
        if not res.success:
            self.message = "No path to walk."
            return
        self.state.reset_progress()
        self.mover.teleport(self.grid.start)
        self.walk_path, self.walk_i = res.path[1:], 0
        self.message = f"Walking the {res.algorithm_name} path..."

    def restart(self):
        self.state.reset_progress()
        self.state.elapsed_ms = 0
        self.mover.teleport(self.grid.start)
        self.walk_path = None
        self.pending_win, self.win_t, self.particles = False, None, []
        self.message = "Level restarted."

    def compare(self):
        from ui.comparison_screen import ComparisonScene
        self.app.change_scene(ComparisonScene(self.app, self.cfg.number, grid=self.grid,
                                              back=lambda: self.app.change_scene(self)))

    def to_menu(self):
        from ui.menu import MenuScene
        self.app.change_scene(MenuScene(self.app))

    def finish_level(self):
        if self.finished:
            return
        self.finished = True
        st = self.state
        self.app.campaign.record_level(self.cfg.number, st.score, st.player_cost, st.par_cost, st.hints_used)
        from ui.victory_screen import VictoryScene
        self.app.change_scene(VictoryScene(self.app, self.cfg, st))

    # ---------- input ----------
    def handle_event(self, ev):
        if self.hud.handle_event(ev):
            return True
        if ev.type != pygame.KEYDOWN:
            return False
        k = ev.key
        if k == pygame.K_SPACE: self.run_ai()
        elif k == pygame.K_RETURN: self.auto_walk()
        elif k == pygame.K_r: self.restart()
        elif k == pygame.K_n and self.win_t is not None: self.finish_level()
        elif k == pygame.K_c: self.compare()
        elif k == pygame.K_p: self.toggle_pause()
        elif k == pygame.K_x: self.skip()
        elif k == pygame.K_TAB: self.cycle_algo(1)
        elif k == pygame.K_ESCAPE: self.to_menu()
        elif pygame.K_1 <= k <= pygame.K_6: self.algo = ALGORITHM_ORDER[k - pygame.K_1]
        else: return False
        return True

    def _held_direction(self):
        keys = pygame.key.get_pressed()
        for dirs, name in (((pygame.K_UP, pygame.K_w), (-1, 0)), ((pygame.K_DOWN, pygame.K_s), (1, 0)),
                           ((pygame.K_LEFT, pygame.K_a), (0, -1)), ((pygame.K_RIGHT, pygame.K_d), (0, 1))):
            if any(keys[d] for d in dirs):
                return name
        return None

    def _step(self, dr, dc):
        self.mover.facing = DIRS[(dr, dc)]
        if self.state.try_move(dr, dc):
            self.mover.step_to(self.state.player)
            self.app.sound.play("step")
            self.pending_win = self.pending_win or self.state.won
            return True
        self.app.sound.play("bump")
        return False

    # ---------- update / draw ----------
    def update(self, dt):
        self.time += dt
        if self.paused:
            return
        st = self.state
        st.tick(dt * 1000)
        if self.anim:
            self.anim.update(dt)
        self.mover.update(dt)

        if self.win_t is not None:
            self.win_t += dt
            self._update_particles(dt)
            if self.win_t > 2.6:
                self.finish_level()
            return
        if self.pending_win and not self.mover.moving:
            self.pending_win, self.win_t = False, 0.0
            self.walk_path = None
            self.app.sound.play("chest")
            self.app.sound.play("win")
            gx, gy = self.renderer.tile_xy(self.grid.goal)
            c = self.renderer.cell
            self.particles = [[gx + c / 2, gy + c / 2, random.uniform(-160, 160), random.uniform(-260, -60),
                               random.choice([COLORS["gold"], (255, 240, 150), COLORS["accent"]])]
                              for _ in range(60)]
            return
        if self.mover.moving or st.won:
            return
        if self.walk_path is not None:
            cell = self.walk_path[self.walk_i]
            self._step(cell[0] - st.player[0], cell[1] - st.player[1])
            self.walk_i += 1
            if self.walk_i >= len(self.walk_path):
                self.walk_path = None
        else:
            d = self._held_direction()
            if d:
                self._step(*d)

    def _update_particles(self, dt):
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 500 * dt

    def draw(self, surf):
        surf.blit(self.bg, (0, 0))
        m = self.mover
        self.renderer.draw(surf, self.time, (m.fpos, m.facing, m.sprite_frame()),
                           chest_open=self.win_t is not None and self.win_t > 0.3)
        x0, y0, w0, h0 = BOARD_AREA                                   # level badge, top-right
        badge = pygame.Rect(x0 + w0 - 122, y0 + 2, 120, 30)
        draw_panel(surf, badge, COLORS["panel"], COLORS["gold"], 2)
        draw_text(surf, f"LEVEL {self.cfg.number} / 5", badge.center, 20, COLORS["gold"], "center")
        for px, py, _, _, col in self.particles:
            pygame.draw.rect(surf, col, (px, py, 6, 6))
        if self.win_t is not None:
            s = 1 + 0.08 * math.sin(self.win_t * 8)
            draw_text(surf, "TREASURE FOUND!", (BOARD_AREA[0] + BOARD_AREA[2] // 2, 80), int(46 * s),
                      COLORS["gold"], "center")
            draw_text(surf, "Press N to continue", (BOARD_AREA[0] + BOARD_AREA[2] // 2, 120), 20,
                      COLORS["text"], "center")
        self.hud.draw(surf, self)
        if self.paused:
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((0, 0, 0, 120))
            surf.blit(veil, (0, 0))
            draw_text(surf, "PAUSED", (WIDTH // 2 - 150, HEIGHT // 2), 64, COLORS["text"], "center")
