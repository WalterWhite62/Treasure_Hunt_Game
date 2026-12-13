import math


def manhattan(a, b):
    """Admissible for 4-directional movement because the cheapest step costs 1."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])
