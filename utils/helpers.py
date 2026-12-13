import pygame

_FONTS, _CACHE = {}, {}


def _font(px):
    if px not in _FONTS:
        _FONTS[px] = pygame.font.Font(None, px)
    return _FONTS[px]


def render_text(text, size, color):
    """Chunky pixel text: render small without anti-aliasing, then scale 2x."""
    key = (text, size, color)
    img = _CACHE.get(key)
    if img is None:
        if len(_CACHE) > 800:
            _CACHE.clear()
        base = _font(max(8, size // 2)).render(text, False, color)
        img = pygame.transform.scale(base, (base.get_width() * 2, base.get_height() * 2))
        _CACHE[key] = img
    return img


def draw_text(surf, text, pos, size=20, color=(226, 232, 240), anchor="topleft", shadow=True):
    img = render_text(text, size, color)
    rect = img.get_rect(**{anchor: pos})
    if shadow:
        surf.blit(render_text(text, size, (8, 12, 22)), rect.move(2, 2))
    surf.blit(img, rect)
    return rect


def text_width(text, size):
    return render_text(text, size, (0, 0, 0)).get_width()


def wrap_text(text, size, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if text_width(trial, size) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + ([line] if line else [])


def draw_wrapped(surf, text, pos, size, color, max_w, line_gap=4):
    y = pos[1]
    for line in wrap_text(text, size, max_w):
        draw_text(surf, line, (pos[0], y), size, color)
        y += render_text(line, size, color).get_height() + line_gap
    return y


def draw_panel(surf, rect, fill, border, width=3):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, (8, 12, 22), rect.move(3, 3))
    pygame.draw.rect(surf, fill, rect)
    pygame.draw.rect(surf, border, rect, width)


def fmt_time(ms):
    s = int(ms // 1000)
    return f"{s // 60:02d}:{s % 60:02d}"
