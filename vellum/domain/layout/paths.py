"""Points, sides and lines of an arrow's path, whose parts are all level or upright."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.grid import crosses

LANE_GAP = 14.0  # between arrows that run side by side
BORDER_CLEARANCE = 12.0  # between a boundary line and an arrow beside it
PORT_GAP = 12.0  # between the ends of two arrows on one side of a box, or an end and a corner


def simplify(points: Sequence[Point]) -> tuple[Point, ...]:
    out: list[Point] = []
    for point in points:
        if out and out[-1] == point:
            continue
        if len(out) >= 2:
            o, m = out[-2], out[-1]
            same_line = (o.x == m.x == point.x) or (o.y == m.y == point.y)
            onward = min(o.x, point.x) <= m.x <= max(o.x, point.x) and min(
                o.y, point.y
            ) <= m.y <= max(o.y, point.y)
            if same_line and onward:
                out[-1] = point
                continue
        out.append(point)
    return tuple(out)


def grown(rect: Rect, by: float) -> Rect:
    return Rect(rect.x - by, rect.y - by, rect.w + 2 * by, rect.h + 2 * by)


def path_crosses(points: Sequence[Point], obstacles: Sequence[Rect]) -> bool:
    return any(
        crosses(p, q, r) for p, q in zip(points, points[1:]) for r in obstacles
    )


def along(points: Sequence[Point], boundaries: Sequence[Rect]) -> list[int]:
    """The parts, by index, that run on or right beside a boundary line."""
    found = []
    for i, (p, q) in enumerate(zip(points, points[1:])):
        level = p.y == q.y
        lo, hi = sorted((p.x, q.x) if level else (p.y, q.y))
        at = p.y if level else p.x
        for r in boundaries:
            lines, start, stop = (
                ((r.top, r.bottom), r.left, r.right) if level else ((r.left, r.right), r.top, r.bottom)
            )
            if min(hi, stop) - max(lo, start) > 1 and any(
                abs(at - line) < BORDER_CLEARANCE - 0.01 for line in lines
            ):
                found.append(i)
                break
    return found


def segment(p: Point, q: Point) -> Rect:
    return Rect(min(p.x, q.x), min(p.y, q.y), abs(q.x - p.x), abs(q.y - p.y))
