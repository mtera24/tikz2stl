import math


def sample_line(
    start: tuple[float, float],
    end: tuple[float, float],
    spacing: float,
) -> list[tuple[float, float]]:
    """Sample a line segment. All lengths are in mm."""

    if not math.isfinite(spacing) or spacing <= 0:
        raise ValueError("Spacing must be finite and positive.")

    x0, y0 = start
    x1, y1 = end

    if not all(math.isfinite(v) for v in (x0, y0, x1, y1)):
        raise ValueError("Coordinates must be finite.")

    dx = x1 - x0
    dy = y1 - y0

    length = math.hypot(dx, dy)
    if not math.isfinite(length):
        raise ValueError("Line length must be finite.")

    if length == 0:
        return [start]

    n = math.ceil(length / spacing)

    points = [start]

    for i in range(1, n):
        t = i / n
        points.append((x0 + t * dx, y0 + t * dy))

    points.append(end)

    return points
