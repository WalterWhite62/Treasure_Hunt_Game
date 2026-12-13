from core.scoring import compute_score, efficiency


class GameState:
    """Everything that changes while the player plays one level."""

    def __init__(self, level_cfg, grid, par_cost):
        self.level, self.grid, self.par_cost = level_cfg, grid, par_cost
        self.algorithms_run = set()     # each distinct AI run counts as one hint
        self.elapsed_ms = 0.0
        self.reset_progress()

    def reset_progress(self):
        self.player = self.grid.start
        self.trail = [self.grid.start]
        self.player_cost = 0
        self.moves = 0
        self.won = False

    def try_move(self, dr, dc):
        if self.won:
            return False
        nxt = (self.player[0] + dr, self.player[1] + dc)
        if not self.grid.passable(nxt):
            return False
        self.player = nxt
        self.player_cost += self.grid.cost(nxt)
        self.moves += 1
        self.trail.append(nxt)
        self.won = nxt == self.grid.goal
        return True

    def tick(self, dt_ms):
        if not self.won:
            self.elapsed_ms += dt_ms

    def register_hint(self, algorithm):
        self.algorithms_run.add(algorithm)

    @property
    def hints_used(self):
        return len(self.algorithms_run)

    @property
    def efficiency(self):
        return efficiency(self.par_cost, self.player_cost)

    @property
    def score(self):
        return compute_score(self.par_cost, self.player_cost, self.hints_used) if self.won else 0


class Campaign:
    """Progress and statistics across the five levels."""

    def __init__(self):
        self.levels = {}      # level number -> dict(score, cost, par, hints)
        self.ai_runs = []     # (algorithm, nodes expanded, path cost, ms)

    def record_level(self, number, score, cost, par, hints):
        self.levels[number] = dict(score=score, cost=cost, par=par, hints=hints)

    def record_ai(self, result):
        self.ai_runs.append((result.algorithm_name, result.nodes_expanded,
                             result.total_cost, result.execution_time_ms))

    @property
    def total_score(self):
        return sum(v["score"] for v in self.levels.values())

    @property
    def total_cost(self):
        return sum(v["cost"] for v in self.levels.values())

    def ai_summary(self):
        """Per-algorithm averages over every AI run made in the campaign."""
        out = {}
        for name, nodes, cost, ms in self.ai_runs:
            out.setdefault(name, []).append((nodes, cost, ms))
        return {n: (len(v), sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v),
                    sum(x[2] for x in v) / len(v)) for n, v in out.items()}
