"""Global settings for Treasure Hunt AI."""
WINDOW_TITLE = "Treasure Hunt AI"
AUTHOR = "Your Name"            # shown on the Credits page

WIDTH, HEIGHT, FPS = 1280, 720, 60
SIDEBAR_W = 320
BOARD_AREA = (10, 10, WIDTH - SIDEBAR_W - 20, HEIGHT - 20)   # x, y, w, h (940 x 700)
MAX_CELL = 64

MOVE_SPEED = 7.5        # player speed, cells per second
EXPLORE_RATE = 70       # explored nodes revealed per second at 1x speed
PATH_RATE = 16          # path cells revealed per second at 1x speed
MAP_ATTEMPTS = 100      # max tries to generate a solvable map

COLORS = {
    "bg": (15, 23, 42), "panel": (30, 41, 59), "panel_light": (51, 65, 85),
    "border": (71, 85, 105), "text": (226, 232, 240), "muted": (148, 163, 184),
    "accent": (56, 189, 248), "gold": (251, 191, 36), "good": (74, 222, 128),
    "bad": (248, 113, 113), "grass": (96, 170, 80), "mud": (139, 90, 43),
    "water": (37, 99, 235), "wall": (92, 84, 76), "bridge": (168, 116, 58),
    "explore_a": (34, 211, 238), "explore_b": (168, 85, 247),
    "path": (251, 146, 60), "start": (34, 197, 94),
}
