from config import EXPLORE_RATE, PATH_RATE, MOVE_SPEED


class SearchAnimator:
    """Reveals a SearchResult over time: explore phase, then the final path.
    Supports pause, resume, skip and speed changes."""

    def __init__(self, result, on_explore, on_path, on_finish=None):
        self.result, self.on_explore, self.on_path, self.on_finish = result, on_explore, on_path, on_finish
        self.speed, self.paused = 1.0, False
        self.phase, self.i, self.acc = "explore", 0, 0.0
        self.total = max(1, len(result.explored_nodes))
        self.explore_rate = max(EXPLORE_RATE, self.total / 5)       # never longer than ~5 s
        self.path_rate = max(PATH_RATE, len(result.path) / 3)
        if not result.explored_nodes:
            self.phase = "path"

    @property
    def active(self):
        return self.phase != "done"

    @property
    def explored_shown(self):
        return self.total if self.phase != "explore" else self.i

    def update(self, dt):
        if self.paused or not self.active:
            return
        self.acc += dt * self.speed * (self.explore_rate if self.phase == "explore" else self.path_rate)
        steps, self.acc = int(self.acc), self.acc % 1
        for _ in range(steps):
            self._step()
            if not self.active:
                break

    def _step(self):
        nodes = self.result.explored_nodes if self.phase == "explore" else self.result.path
        if self.i < len(nodes):
            (self.on_explore(nodes[self.i], self.i, self.total) if self.phase == "explore"
             else self.on_path(nodes[self.i]))
            self.i += 1
        if self.i >= len(nodes):
            if self.phase == "explore":
                self.phase, self.i = "path", 0
                if not self.result.path:
                    self._finish()
            else:
                self._finish()

    def _finish(self):
        self.phase = "done"
        if self.on_finish:
            self.on_finish()

    def skip(self):
        while self.active:
            self._step()


class Mover:
    """Smooth grid-to-grid movement of the explorer."""

    def __init__(self, pos, speed=MOVE_SPEED):
        self.speed = speed
        self.teleport(pos)
        self.facing, self.clock = "down", 0.0

    def teleport(self, pos):
        self.pos, self.fpos, self.target = pos, [float(pos[0]), float(pos[1])], None

    @property
    def moving(self):
        return self.target is not None

    def step_to(self, pos):
        if self.target is None:
            self.target = pos

    def update(self, dt):
        self.clock += dt
        if self.target is None:
            return False
        tr, tc = self.target
        dr, dc = tr - self.fpos[0], tc - self.fpos[1]
        dist = (dr * dr + dc * dc) ** 0.5
        move = self.speed * dt
        if dist <= move:
            self.fpos, self.pos, self.target = [float(tr), float(tc)], self.target, None
            return True
        self.fpos[0] += dr / dist * move
        self.fpos[1] += dc / dist * move
        return False

    def sprite_frame(self):
        return 1 + int(self.clock * 10) % 2 if self.moving else 0
