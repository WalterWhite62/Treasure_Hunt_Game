"""Procedural sound effects and chiptune music (no audio files needed).
If no audio device is available the game simply runs silently."""
import numpy as np
import pygame

RATE = 22050


def _tone(freq, dur, vol=0.4, kind="square", decay=3.0):
    t = np.arange(int(RATE * dur)) / RATE
    if kind == "noise":
        wave = np.random.uniform(-1, 1, t.size)
    elif kind == "sine":
        wave = np.sin(2 * np.pi * freq * t)
    else:
        wave = np.sign(np.sin(2 * np.pi * freq * t))
    return wave * np.exp(-decay * t / dur) * vol


def _make(arr):
    return pygame.mixer.Sound(buffer=(np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())


def _midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class SoundManager:
    def __init__(self):
        self.ok, self.muted, self.volume = False, False, 0.6
        self.sounds, self.music = {}, None
        try:
            pygame.mixer.init(frequency=RATE, size=-16, channels=1, buffer=512)
            self.ok = True
            self._build()
        except Exception:
            self.ok = False

    def _build(self):
        S = self.sounds
        S["step"] = _make(_tone(180, 0.05, 0.25, "noise", 6))
        S["bump"] = _make(_tone(90, 0.12, 0.4, "square", 5))
        S["click"] = _make(_tone(660, 0.07, 0.3, "square", 6))
        S["run"] = _make(np.concatenate([_tone(f, 0.07, 0.3) for f in (440, 660, 880)]))
        S["chest"] = _make(np.concatenate([_tone(_midi(m), 0.12, 0.35) for m in (72, 76, 79, 84)]))
        S["win"] = _make(np.concatenate([_tone(_midi(m), 0.16, 0.35, decay=2)
                                         for m in (72, 76, 79, 84, 79, 84, 88)]))
        tune = [69, 72, 74, 76, 74, 72, 69, 67, 69, 72, 76, 79, 76, 72, 69, 67,
                65, 69, 72, 74, 72, 69, 65, 64, 62, 65, 69, 72, 69, 65, 62, 64]
        bass = [45, 45, 52, 52, 41, 41, 48, 48, 43, 43, 50, 50, 45, 45, 52, 52]
        lead = np.concatenate([_tone(_midi(m), 0.2, 0.16, "square", 1.5) for m in tune])
        low = np.concatenate([_tone(_midi(m), 0.4, 0.22, "sine", 0.8) for m in bass])
        self.music = _make(lead[:low.size] + low[:lead.size])
        self._apply_volume()

    def _apply_volume(self):
        if self.ok and self.music:
            self.music.set_volume(0 if self.muted else self.volume * 0.35)

    def start_music(self):
        if self.ok and self.music:
            self.music.play(loops=-1)

    def play(self, name):
        if self.ok and not self.muted and name in self.sounds:
            s = self.sounds[name]
            s.set_volume(self.volume)
            s.play()

    def set_volume(self, v):
        self.volume = max(0.0, min(1.0, v))
        self._apply_volume()

    def toggle_mute(self):
        self.muted = not self.muted
        self._apply_volume()
