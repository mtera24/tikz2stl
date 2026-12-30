import math


def sample_line(
    start: tuple[float, float],
    end: tuple[float, float],
    spacing: float,
    max_points: int = 100_000,
    ) -> list[tuple[float, float]]:
    """Sample a line segment. All lengths are in mm."""

    if not math.isfinite(spacing) or spacing <= 0:
        raise ValueError("Spacing must be finite and positive.")

    # 生成点数の上限は正の整数に限定する。
    if type(max_points) is not int or max_points < 1:
        raise ValueError("Max points must be a positive integer.")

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

    # 分割数の計算時に発生するオーバーフローを検出する。
    ratio = length / spacing

    if not math.isfinite(ratio):
        raise ValueError("Subdivision ratio must be finite.")

    # アンダーフローが発生しても最低1区間を確保する。
    n = max(1, math.ceil(ratio))

    # 過大なメモリ消費を防ぐため、点列生成前に検査する。
    # 生成点数は分割数より1点多い。
    if n + 1 > max_points:
        raise ValueError("Point count exceeds max_points.")

    points = [start]

    for i in range(1, n):
        t = i / n
        points.append((x0 + t * dx, y0 + t * dy))

    points.append(end)

    return points

def sample_polyline(
    vertices: list[tuple[float, float]],
    spacing: float,
    max_points: int = 100_000,
) -> list[tuple[float, float]]:
    """Sample a polyline. All lengths are in mm."""

    # 空の頂点リストは図形として扱わない。
    if not vertices:
        raise ValueError("At least one vertex is required.")

    # 1頂点の場合も既存関数で入力値を検証する。
    if len(vertices) == 1:
        return sample_line(vertices[0], vertices[0], spacing, max_points)

    # 最初の線分を生成する。
    points = sample_line(
        vertices[0], vertices[1], spacing, max_points
    )

    # 2本目以降の線分を順番に追加する。
    for i in range(1, len(vertices) - 1):
        # 接続点は既に存在するため、追加可能な点数を計算する。
        remaining = max_points - len(points)

        # 接続点1個分を含めた上限を次の線分に設定する。
        segment = sample_line(
            vertices[i],
            vertices[i + 1],
            spacing,
            max_points=remaining + 1,
        )

        # 接続点の重複を避けて追加する。
        points.extend(segment[1:])

    return points
