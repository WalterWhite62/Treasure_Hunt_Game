def lerp_color(a, b, t):
    """Blend RGB tuple a -> b. t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
