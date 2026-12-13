import pygame

from config import WIDTH, HEIGHT, FPS, WINDOW_TITLE
from core.game_state import Campaign
from ui.hud import Button
from ui.sprites import SpriteBook
from utils.sound import SoundManager


class App:
    """Window, main loop, scene switching with fades, and global keys."""

    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.sprites, self.sound, self.campaign = SpriteBook(), SoundManager(), Campaign()
        Button.sfx = lambda: self.sound.play("click")
        self.running, self.fade, self.fade_dir, self._next = True, 0.0, 0, None
        from ui.menu import MenuScene
        self.scene = MenuScene(self)
        self.sound.start_music()

    def change_scene(self, scene):
        if self._next is None:
            self._next, self.fade_dir = scene, 1

    def _global_key(self, ev):
        if ev.key == pygame.K_m:
            self.sound.toggle_mute()
        elif ev.key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif ev.key == pygame.K_MINUS:
            self.sound.set_volume(self.sound.volume - 0.1)
        elif ev.key == pygame.K_EQUALS:
            self.sound.set_volume(self.sound.volume + 0.1)

    def step(self, dt):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False
            elif self.fade_dir == 0:
                if ev.type == pygame.KEYDOWN:
                    self._global_key(ev)
                self.scene.handle_event(ev)
        self.scene.update(dt)
        if self.fade_dir:
            self.fade += self.fade_dir * 900 * dt
            if self.fade >= 255 and self.fade_dir == 1:
                self.scene, self._next, self.fade_dir = self._next, None, -1
            elif self.fade <= 0 and self.fade_dir == -1:
                self.fade, self.fade_dir = 0, 0
        self.scene.draw(self.window)
        if self.fade > 0:
            veil = pygame.Surface((WIDTH, HEIGHT))
            veil.set_alpha(int(min(255, self.fade)))
            self.window.blit(veil, (0, 0))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.step(min(self.clock.tick(FPS) / 1000, 0.05))
        pygame.quit()