"""Matplotlib bar charts for the Algorithm Laboratory (rendered off-screen)."""
import pygame

from algorithms.registry import ALGORITHM_ORDER, ALGORITHM_COLORS


def render_charts(rows, size=(820, 270), title_suffix=""):
    """rows: {name: {"expanded", "cost", "ms"}} (real or averaged measurements).
    Returns a pygame Surface, or None if matplotlib is missing."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    names = [n for n in ALGORITHM_ORDER if n in rows]
    colors = [tuple(v / 255 for v in ALGORITHM_COLORS[n]) for n in names]
    data = [("Nodes expanded", "expanded"), ("Path cost", "cost"), ("Runtime (ms)", "ms")]
    fig, axes = plt.subplots(1, 3, figsize=(size[0] / 100, size[1] / 100), dpi=100)
    fig.patch.set_facecolor("#1e293b")
    for ax, (title, key) in zip(axes, data):
        vals = [rows[n][key] for n in names]
        bars = ax.bar(names, vals, color=colors, edgecolor="#0f172a")
        ax.set_facecolor("#0f172a")
        ax.set_title(title + title_suffix, color="#e2e8f0", fontsize=9)
        ax.tick_params(colors="#94a3b8", labelsize=7)
        plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
        for sp in ax.spines.values():
            sp.set_color("#475569")
        ax.bar_label(bars, fmt="%.3g", color="#e2e8f0", fontsize=7)
        ax.margins(y=0.18)
    fig.tight_layout()
    fig.canvas.draw()
    surf = pygame.image.frombuffer(bytes(fig.canvas.buffer_rgba()), fig.canvas.get_width_height(), "RGBA")
    plt.close(fig)
    return surf.convert_alpha()


def save_charts(rows, path="comparison_charts.png"):
    surf = render_charts(rows, (1200, 400))
    if surf is None:
        return False
    pygame.image.save(surf, path)
    return True

