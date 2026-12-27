"""Wilson score interval for a proportion."""
from math import sqrt


def wilson(hits: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p, d = hits / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def show(hits: int, n: int) -> str:
    if n == 0:
        return "0/0 (no data)"
    low, high = wilson(hits, n)
    return f"{hits}/{n} ({low:.0%} to {high:.0%})"
