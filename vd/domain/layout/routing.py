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
                exit_ = _on_side(a, Side.RIGHT if right else Side.LEFT, a.center.y)
                entry = _on_side(b, Side.TOP if down else Side.BOTTOM, b.center.x)
                routes.append(
                    Route(edge.source, edge.target, (exit_, Point(entry.x, exit_.y), entry))
                )
                continue
            points = (_on_side(a, sides[0], coord), _on_side(b, sides[1], coord))
            routes.append(Route(edge.source, edge.target, points))
        return Routes(routes=tuple(routes))
