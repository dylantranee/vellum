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


def _opposite(side: Side) -> Side:
    return {
        Side.TOP: Side.BOTTOM,
        Side.BOTTOM: Side.TOP,
        Side.LEFT: Side.RIGHT,
        Side.RIGHT: Side.LEFT,
    }[side]


def _perpendicular(side: Side) -> str:
    """The axis of travel across ``side``'s perpendicular: "x" or "y"."""
    return "x" if side in (Side.TOP, Side.BOTTOM) else "y"


def _facing(rect: Rect, other: Rect, axis: str) -> Side:
    """The side of ``rect`` on ``axis`` ("x": left/right) that faces ``other``."""
    if axis == "x":
        return Side.RIGHT if other.center.x > rect.center.x else Side.LEFT
    return Side.BOTTOM if other.center.y > rect.center.y else Side.TOP


def _midpoint_coord(rect: Rect, side: Side) -> float:
    return rect.center.x if side in (Side.TOP, Side.BOTTOM) else rect.center.y


def _l_path(a: Rect, b: Rect, source_side: Side, target_side: Side) -> tuple[Point, ...]:
    exit_ = _on_side(a, source_side, _midpoint_coord(a, source_side))
    entry = _on_side(b, target_side, _midpoint_coord(b, target_side))
    if source_side in (Side.TOP, Side.BOTTOM):
        return (exit_, Point(exit_.x, entry.y), entry)
    return (exit_, Point(entry.x, exit_.y), entry)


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
            if edge.from_side or edge.to_side:
                from_side = edge.from_side or _facing(a, b, _perpendicular(edge.to_side))
                to_side = edge.to_side or _facing(b, a, _perpendicular(from_side))
                path = _l_path(a, b, from_side, to_side)
                routes.append(Route(edge.source, edge.target, path))
                continue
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
                horizontal = Side.RIGHT if right else Side.LEFT
                vertical = Side.BOTTOM if down else Side.TOP
                path = _l_path(a, b, horizontal, _opposite(vertical))
                if _path_crosses(path, obstacles):
                    path = _l_path(a, b, vertical, _opposite(horizontal))
                routes.append(Route(edge.source, edge.target, path))
                continue
            points = (_on_side(a, sides[0], coord), _on_side(b, sides[1], coord))
            routes.append(Route(edge.source, edge.target, points))
        return Routes(routes=tuple(routes))
