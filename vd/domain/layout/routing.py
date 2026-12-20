"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from vd.domain.layout.geometry import Point, Rect
from vd.domain.layout.problem import LabelWrapper, LayoutEdge
from vd.domain.layout.scene import Route, Routes


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(self, placed: Mapping[str, Rect], edges: Sequence[LayoutEdge]) -> Routes:
        """Route ``edges`` between the ``placed`` node rects (also the obstacles)."""
        routes = []
        for edge in edges:
            a, b = placed[edge.source], placed[edge.target]
            if max(a.left, b.left) < min(a.right, b.right):
                x = (max(a.left, b.left) + min(a.right, b.right)) / 2
                points = (Point(x, a.bottom), Point(x, b.top))
            else:
                y = (max(a.top, b.top) + min(a.bottom, b.bottom)) / 2
                points = (Point(a.right, y), Point(b.left, y))
            routes.append(Route(edge.source, edge.target, points))
        return Routes(routes=tuple(routes))
