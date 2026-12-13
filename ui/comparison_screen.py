import pygame

from config import COLORS, WIDTH, HEIGHT
from algorithms.registry import ALGORITHM_ORDER, ALGORITHM_COLORS, run_all
from core.level import LEVELS, get_level
from core.level_builder import build_grid
from ui.compare_chart import render_charts, save_charts
from ui.hud import Button
from ui.renderer import Renderer
from utils.helpers import draw_text, draw_panel, draw_wrapped

NOTE = ("BFS minimises the number of STEPS on a uniform-cost map; on weighted terrain it can return an "
        "expensive route. UCS, Dijkstra and A* minimise total terrain COST (A* with the admissible "
        "Manhattan heuristic). Greedy and DFS give no optimality guarantee. Every number here comes "
        "from real runs on the exact same grid.")
COLS = [("Algorithm", 16, "topleft"), ("OK", 150, "topleft"), ("Expanded", 330, "topright"),
        ("Cost", 410, "topright"), ("Steps", 490, "topright"), ("ms", 570, "topright"),
        ("Optimal", 680, "topright")]


class ComparisonScene:
    """AI ALGORITHM LABORATORY: all six algorithms on the same grid + real measurements."""

    def __init__(self, app, level=1, grid=None, back=None):
        self.app, self.level, self.back, self.n_maps = app, level, back, 20
        self.grid, self.mode, self.rows, self.results = grid, "single", {}, {}
        self.selected, self.charts, self.status = "A*", None, ""
        self.renderer = Renderer(app.sprites, area=(20, 110, 400, 400))
        self.table_top = 112
        specs = [("<", 40, lambda: self.set_level(-1), None, 112), (">", 40, lambda: self.set_level(1), None, 22),
                 ("RUN CURRENT MAP", 170, self.run_single, (30, 110, 160), 8),
                 ("NEW MAP", 120, self.new_map, None, 8),
                 ("AVERAGE OVER N", 170, self.run_average, (30, 110, 160), 92),
                 ("-", 34, lambda: self.change_n(-5), None, 6), ("+", 34, lambda: self.change_n(5), None, 22),
                 ("SAVE PNG", 110, self.save, None, 8), ("BACK", 80, self.go_back, None, 0)]
        self.buttons, x = [], 20
        for text, w, fn, color, gap in specs:
            self.buttons.append(Button((x, 62, w, 34), text, fn, 16, color))
            if text == "<":
                self.level_lbl_x = x + w + 14
            if text == "AVERAGE OVER N":
                self.n_lbl_x = x + w + 12
            x += w + gap
        if self.grid is None:
            self.grid = build_grid(get_level(level))
        self.run_single()

    # ---------- experiments ----------
    def _set_preview(self):
        self.renderer.setup(self.grid, get_level(self.level))
        self._paint_selected()

    def _paint_selected(self):
        self.renderer.clear_overlay()
        res = self.results.get(self.selected)
        if res:
            n = max(1, len(res.explored_nodes))
            for i, p in enumerate(res.explored_nodes):
                self.renderer.paint_explored(p, i / n)
            for p in res.path:
                self.renderer.paint_path(p)

    def _summarise(self, results):
        best = min((r.total_cost for r in results.values() if r.success), default=None)
        return {n: dict(success=r.success, expanded=r.nodes_expanded, cost=r.total_cost,
                        steps=r.path_length, ms=r.execution_time_ms,
                        optimal=r.success and r.total_cost == best) for n, r in results.items()}

    def run_single(self):
        self.mode = "single"
        self.results = run_all(self.grid)
        self.rows = self._summarise(self.results)
        self.status = f"Level {self.level}: one map, all six algorithms."
        self._set_preview()
        self._charts()

    def new_map(self):
        self.grid = build_grid(get_level(self.level))
        self.run_single()

    def run_average(self):
        cfg, acc = get_level(self.level), {n: dict(success=0, expanded=0, cost=0, steps=0, ms=0, optimal=0)
                                           for n in ALGORITHM_ORDER}
        for _ in range(self.n_maps):
            grid = build_grid(cfg)
            self.grid, self.results = grid, run_all(grid)
            for n, row in self._summarise(self.results).items():
                for k in acc[n]:
                    acc[n][k] += row[k]
        self.mode, k = "average", self.n_maps
        self.rows = {n: dict(success=a["success"] == k, expanded=a["expanded"] / k, cost=a["cost"] / k,
                             steps=a["steps"] / k, ms=a["ms"] / k, optimal=a["optimal"] / k)
                     for n, a in acc.items()}
        self.status = f"Level {self.level}: averages over {k} generated maps (same map for all six per run)."
        self._set_preview()
        self._charts()

    def _charts(self):
        self.charts = render_charts(self.rows)

    def set_level(self, d):
        self.level = (self.level - 1 + d) % len(LEVELS) + 1
        self.new_map()

    def change_n(self, d):
        self.n_maps = max(5, min(100, self.n_maps + d))

    def save(self):
        ok = save_charts(self.rows)
        self.status = "Saved comparison_charts.png" if ok else "Install matplotlib to save charts."

    def go_back(self):
        if self.back:
            self.back()
        else:
            from ui.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))

    # ---------- scene API ----------
    def handle_event(self, ev):
        for b in self.buttons:
            if b.handle(ev):
                return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, name in enumerate(ALGORITHM_ORDER):
                if pygame.Rect(450, self.table_top + 36 + i * 32, 810, 32).collidepoint(ev.pos):
                    self.selected = name
                    self._paint_selected()
                    return True
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.go_back()
            return True
        return False

    def update(self, dt):
        pass

    def draw(self, surf):
        surf.fill(COLORS["bg"])
        draw_text(surf, "AI ALGORITHM LABORATORY", (20, 14), 36, COLORS["gold"])
        draw_text(surf, f"LEVEL {self.level}", (self.level_lbl_x, 70), 20, COLORS["text"])
        draw_text(surf, f"N = {self.n_maps}", (self.n_lbl_x, 72), 18, COLORS["text"])
        for b in self.buttons:
            b.draw(surf)
        draw_text(surf, self.status, (20, 100), 15, COLORS["muted"])
        self.renderer.draw(surf, 0)
        draw_text(surf, f"Preview: {self.selected}  (click a row)", (20, 520), 16, COLORS["accent"])
        # table
        tx, ty = 450, self.table_top
        draw_panel(surf, (tx, ty, 810, 36 + 6 * 32 + 6), COLORS["panel"], COLORS["border"], 2)
        for label, x, anchor in COLS:
            draw_text(surf, label if label != "Optimal" or self.mode == "single" else "Optimal %",
                      (tx + x, ty + 8), 17, COLORS["accent"], anchor)
        for i, name in enumerate(ALGORITHM_ORDER):
            row, y = self.rows[name], ty + 36 + i * 32
            if name == self.selected:
                pygame.draw.rect(surf, COLORS["panel_light"], (tx + 3, y, 804, 30))
            pygame.draw.rect(surf, ALGORITHM_COLORS[name], (tx + 6, y + 6, 6, 18))
            ok = row["success"]
            opt = ("-" if not ok else ("YES" if row["optimal"] else "NO")) if self.mode == "single" \
                else f"{row['optimal'] * 100:.0f}%"
            vals = [("OK" if ok else "FAIL", 150, "topleft"), (f"{row['expanded']:.0f}", 330, "topright"),
                    (f"{row['cost']:.1f}" if self.mode == "average" else f"{row['cost']}", 410, "topright"),
                    (f"{row['steps']:.1f}" if self.mode == "average" else f"{row['steps']}", 490, "topright"),
                    (f"{row['ms']:.3f}", 570, "topright"), (opt, 680, "topright")]
            draw_text(surf, name, (tx + 20, y + 5), 18, COLORS["text"])
            for text, x, anchor in vals:
                col = COLORS["good"] if text in ("YES", "OK") else COLORS["bad"] if text in ("NO", "FAIL") \
                    else COLORS["text"]
                draw_text(surf, text, (tx + x, y + 5), 18, col, anchor)
        draw_wrapped(surf, NOTE, (tx, ty + 36 + 6 * 32 + 16), 15, COLORS["muted"], 810, 2)
        if self.charts:
            surf.blit(self.charts, (440, HEIGHT - 280))
        else:
            draw_text(surf, "Install matplotlib to see charts: pip install matplotlib",
                      (450, HEIGHT - 200), 18, COLORS["bad"])
