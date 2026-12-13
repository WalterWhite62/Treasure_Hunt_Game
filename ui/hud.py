import pygame

from config import COLORS, WIDTH, HEIGHT, SIDEBAR_W
from algorithms.registry import ALGORITHM_ORDER, ALGORITHM_INFO
from utils.helpers import draw_text, draw_panel, draw_wrapped, fmt_time, text_width

SIDEBAR_X = WIDTH - SIDEBAR_W


class Button:
    sfx = None   # set by App: plays the click sound

    def __init__(self, rect, text, on_click, size=18, color=None):
        self.rect, self.text, self.on_click, self.size = pygame.Rect(rect), text, on_click, size
        self.color = color or COLORS["panel_light"]
        self.enabled, self.hover, self.down = True, False, False

    def handle(self, ev):
        if ev.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(ev.pos)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos):
            self.down = self.enabled
            return self.enabled
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            fire = self.down and self.rect.collidepoint(ev.pos)
            self.down = False
            if fire:
                if Button.sfx:
                    Button.sfx()
                self.on_click()
                return True
        return False

    def draw(self, surf):
        c = self.color if self.enabled else (40, 48, 62)
        if self.enabled and self.hover:
            c = tuple(min(255, v + 25) for v in c)
        r = self.rect.move(0, 2 if self.down else 0)
        pygame.draw.rect(surf, (8, 12, 22), r.move(0, 3))
        pygame.draw.rect(surf, c, r)
        pygame.draw.rect(surf, (255, 255, 255, 40), (r.x + 2, r.y + 2, r.w - 4, 2))
        pygame.draw.rect(surf, COLORS["border"], r, 2)
        draw_text(surf, self.text, r.center, self.size, COLORS["text"] if self.enabled else COLORS["muted"],
                  "center")


class Slider:
    def __init__(self, rect, lo, hi, value, on_change):
        self.rect, self.lo, self.hi, self.value, self.on_change = pygame.Rect(rect), lo, hi, value, on_change
        self.drag = False

    def _set(self, x):
        t = (x - self.rect.x) / self.rect.w
        self.value = self.lo + max(0, min(1, t)) * (self.hi - self.lo)
        self.on_change(self.value)

    def handle(self, ev):
        grab = self.rect.inflate(8, 16)
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and grab.collidepoint(ev.pos):
            self.drag = True
            self._set(ev.pos[0])
            return True
        if ev.type == pygame.MOUSEMOTION and self.drag:
            self._set(ev.pos[0])
            return True
        if ev.type == pygame.MOUSEBUTTONUP and self.drag:
            self.drag = False
            return True
        return False

    def draw(self, surf):
        pygame.draw.rect(surf, (8, 12, 22), self.rect.inflate(0, -4))
        t = (self.value - self.lo) / (self.hi - self.lo)
        pygame.draw.rect(surf, COLORS["accent"], (self.rect.x, self.rect.centery - 3, self.rect.w * t, 6))
        pygame.draw.rect(surf, COLORS["text"], (self.rect.x + self.rect.w * t - 5, self.rect.y, 10, self.rect.h))


LEGEND = [("Grass  (1)", COLORS["grass"]), ("Mud  (3)", COLORS["mud"]), ("Water  (5)", COLORS["water"]),
          ("Bridge  (1)", COLORS["bridge"]), ("Wall", COLORS["wall"]), ("Start", COLORS["start"]),
          ("Explored", COLORS["explore_a"]), ("AI path", COLORS["path"]), ("Treasure", COLORS["gold"])]


class HUD:
    """Right-hand sidebar: algorithm picker, controls, speed slider, stats, legend."""

    def __init__(self, scene):
        self.scene = scene
        x, w = SIDEBAR_X + 14, SIDEBAR_W - 28
        B = lambda *a, **k: Button(*a, **k)
        self.prev = B((x, 142, 36, 30), "<", lambda: scene.cycle_algo(-1))
        self.next = B((x + w - 36, 142, 36, 30), ">", lambda: scene.cycle_algo(1))
        self.run = B((x, 178, w, 34), "RUN AI  [SPACE]", scene.run_ai, 20, (30, 110, 160))
        half = (w - 8) // 2
        self.pause = B((x, 218, half, 30), "PAUSE  [P]", scene.toggle_pause, 16)
        self.buttons = [self.prev, self.next, self.run, self.pause,
                        B((x + half + 8, 218, half, 30), "RESET VIZ", scene.reset_viz, 16),
                        B((x, 252, half, 30), "SKIP  [X]", scene.skip, 16),
                        B((x + half + 8, 252, half, 30), "AUTO-WALK", scene.auto_walk, 16),
                        B((x, 286, half, 30), "RESTART [R]", scene.restart, 16),
                        B((x + half + 8, 286, half, 30), "LAB  [C]", scene.compare, 16)]
        self.slider = Slider((x, 340, w, 16), 0.25, 4.0, 1.0, scene.set_speed)
        self.widgets = self.buttons + [self.slider]

    def handle_event(self, ev):
        return any(w.handle(ev) for w in self.widgets)

    def draw(self, surf, s):
        st, cfg = s.state, s.cfg
        x, w = SIDEBAR_X + 14, SIDEBAR_W - 28
        draw_panel(surf, (SIDEBAR_X, 0, SIDEBAR_W, HEIGHT), COLORS["panel"], COLORS["border"])
        y = draw_wrapped(surf, cfg.title, (x, 14), 22, COLORS["gold"], w, 2)
        y = draw_wrapped(surf, s.message, (x, y + 2), 15, COLORS["muted"], w, 1)
        draw_text(surf, "ALGORITHM", (x, 124), 15, COLORS["muted"])
        draw_text(surf, s.algo + ("  *" if s.algo == cfg.algorithm or s.algo in cfg.extra else ""),
                  (SIDEBAR_X + SIDEBAR_W // 2, 157), 22, COLORS["accent"], "center")
        self.pause.text = "RESUME [P]" if s.paused else "PAUSE  [P]"
        for b in self.buttons:
            b.draw(surf)
        draw_text(surf, f"ANIMATION SPEED  {self.slider.value:.2f}x", (x, 322), 15, COLORS["muted"])
        self.slider.draw(surf)

        ai = s.current
        shown = s.anim.explored_shown if s.anim else (ai.nodes_expanded if ai else 0)
        rows = [("Your cost", f"{st.player_cost}"), ("Par cost", f"{st.par_cost}"),
                ("AI path cost", f"{ai.total_cost}" if ai and ai.success else "-"),
                ("Nodes explored", f"{shown}" + (f" / {ai.nodes_expanded}" if ai else "")),
                ("Time", fmt_time(st.elapsed_ms)), ("Hints used", f"{st.hints_used}"),
                ("Score", f"{st.score}" if st.won else "-")]
        y = 372
        for k, v in rows:
            draw_text(surf, k, (x, y), 17, COLORS["muted"])
            draw_text(surf, v, (x + w, y), 17, COLORS["text"], "topright")
            y += 21
        y += 6
        for i, (label, color) in enumerate(LEGEND):
            lx, ly = x + (i % 2) * (w // 2), y + (i // 2) * 19
            pygame.draw.rect(surf, color, (lx, ly + 2, 12, 12))
            pygame.draw.rect(surf, (8, 12, 22), (lx, ly + 2, 12, 12), 1)
            draw_text(surf, label, (lx + 18, ly), 14, COLORS["muted"])
        draw_text(surf, "ESC menu  TAB algo  M mute", (SIDEBAR_X + SIDEBAR_W // 2, HEIGHT - 12), 14,
                  COLORS["muted"], "midbottom")