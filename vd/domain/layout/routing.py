"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from vd.domain.layout.geometry import Point, Rect, Side
from vd.domain.layout.problem import LabelWrapper, LayoutEdge
from vd.domain.layout.scene import Route, Routes


def _on_side(rect: Rect, side: Side, coord: float) -> Point:
    """The point on ``side`` of ``rect`` at ``coord`` along that side."""
    if side is Side.TOP:
        return Point(coord, rect.top)
    if side is Side.BOTTOM:
        return Point(coord, rect.bottom)
    if side is Side.LEFT:
        return Point(rect.left, coord)
    return Point(rect.right, coord)


def _crosses(p: Point, q: Point, rect: Rect) -> bool:
    """Whether the axis-aligned segment ``p``-``q`` enters ``rect``'s interior."""
    return (
        min(p.x, q.x) < rect.right
        and max(p.x, q.x) > rect.left
        and min(p.y, q.y) < rect.bottom
        and max(p.y, q.y) > rect.top
    )


def _path_crosses(points: Sequence[Point], obstacles: Sequence[Rect]) -> bool:
    return any(
        _crosses(p, q, r) for p, q in zip(points, points[1:]) for r in obstacles
    )


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(self, placed: Mapping[str, Rect], edges: Sequence[LayoutEdge]) -> Routes:
        """Route ``edges`` between the ``placed`` node rects (also the obstacles)."""
        routes = []
        for edge in edges:
            a, b = placed[edge.source], placed[edge.target]
            if max(a.left, b.left) < min(a.right, b.right):
                coord = (max(a.left, b.left) + min(a.right, b.right)) / 2
                down = b.center.y > a.center.y
                sides = (Side.BOTTOM, Side.TOP) if down else (Side.TOP, Side.BOTTOM)
            elif max(a.top, b.top) < min(a.bottom, b.bottom):
                coord = (max(a.top, b.top) + min(a.bottom, b.bottom)) / 2
                right = b.center.x > a.center.x
                sides = (Side.RIGHT, Side.LEFT) if right else (Side.LEFT, Side.RIGHT)
            else:
                right = b.center.x > a.center.x
                down = b.center.y > a.center.y
                obstacles = [
                    r for k, r in placed.items() if k not in (edge.source, edge.target)
                ]
                exit_ = _on_side(a, Side.RIGHT if right else Side.LEFT, a.center.y)
                entry = _on_side(b, Side.TOP if down else Side.BOTTOM, b.center.x)
                path = (exit_, Point(entry.x, exit_.y), entry)
                if _path_crosses(path, obstacles):
                    exit_ = _on_side(a, Side.BOTTOM if down else Side.TOP, a.center.x)
                    entry = _on_side(b, Side.LEFT if right else Side.RIGHT, b.center.y)
                    path = (exit_, Point(exit_.x, entry.y), entry)
                routes.append(Route(edge.source, edge.target, path))
                continue
            points = (_on_side(a, sides[0], coord), _on_side(b, sides[1], coord))
            routes.append(Route(edge.source, edge.target, points))
        return Routes(routes=tuple(routes))
