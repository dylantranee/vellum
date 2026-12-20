"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from vd.domain.layout.geometry import Point, Rect, Side
from vd.domain.layout.problem import LabelWrapper, LayoutEdge
from vd.domain.layout.scene import PlacedLabel, Route, Routes

MAX_LABEL_WIDTH = 180.0
LABEL_GAP = 8.0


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


def _l_path(
    a: Rect,
    b: Rect,
    source_side: Side,
    target_side: Side,
    exit_coord: float | None = None,
    entry_coord: float | None = None,
) -> tuple[Point, ...]:
    if exit_coord is None:
        exit_coord = _midpoint_coord(a, source_side)
    if entry_coord is None:
        entry_coord = _midpoint_coord(b, target_side)
    exit_ = _on_side(a, source_side, exit_coord)
    entry = _on_side(b, target_side, entry_coord)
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


def _overlaps(r: Rect, s: Rect) -> bool:
    return r.left < s.right and s.left < r.right and r.top < s.bottom and s.top < r.bottom


def _path_crosses(points: Sequence[Point], obstacles: Sequence[Rect]) -> bool:
    return any(
        _crosses(p, q, r) for p, q in zip(points, points[1:]) for r in obstacles
    )


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(self, placed: Mapping[str, Rect], edges: Sequence[LayoutEdge]) -> Routes:
        """Route ``edges`` between the ``placed`` node rects (also the obstacles)."""
        plans = [self._plan(placed, edge) for edge in edges]
        ports = _spread_ports(placed, edges, plans)
        routes = []
        warnings: list[str] = []
        for i, (edge, (straight, source_side, target_side)) in enumerate(
            zip(edges, plans)
        ):
            a, b = placed[edge.source], placed[edge.target]
            if straight:
                if source_side in (Side.TOP, Side.BOTTOM):
                    lo, hi = max(a.left, b.left), min(a.right, b.right)
                else:
                    lo, hi = max(a.top, b.top), min(a.bottom, b.bottom)
                coord = ports.get((i, "source"), ports.get((i, "target"), (lo + hi) / 2))
                coord = min(max(coord, lo), hi)
                points = (
                    _on_side(a, source_side, coord),
                    _on_side(b, target_side, coord),
                )
            else:
                points = _l_path(
                    a,
                    b,
                    source_side,
                    target_side,
                    ports.get((i, "source")),
                    ports.get((i, "target")),
                )
            crossed = [
                k
                for k, r in placed.items()
                if k not in (edge.source, edge.target) and _path_crosses(points, [r])
            ]
            if crossed:
                warnings.append(
                    f"route of {edge.source} -> {edge.target} crosses {', '.join(crossed)}"
                )
            label = None
            if edge.label:
                label, clear = self._place_label(edge, points, list(placed.values()))
                if not clear:
                    warnings.append(
                        f"label of {edge.source} -> {edge.target} overlaps a node"
                    )
            routes.append(Route(edge.source, edge.target, points, label))
        return Routes(routes=tuple(routes), warnings=tuple(warnings))

    def _place_label(
        self, edge: LayoutEdge, points: Sequence[Point], nodes: Sequence[Rect]
    ) -> tuple[PlacedLabel, bool]:
        """The label and whether it found a slot clear of every node."""
        length, p, q = max(
            ((abs(q.x - p.x) + abs(q.y - p.y), p, q) for p, q in zip(points, points[1:])),
            key=lambda s: s[0],
        )
        # A label lies across a vertical segment, so only a horizontal one
        # bounds its width. Round away float noise (358.9 - 158.9 != 200).
        horizontal = p.y == q.y
        width = min(MAX_LABEL_WIDTH, length - 20) if horizontal else MAX_LABEL_WIDTH
        block = self._wrap_label(edge.label, round(width, 6))
        w, h = block.size.w, block.size.h
        mid = Point((p.x + q.x) / 2, (p.y + q.y) / 2)
        candidates = (
            Rect(mid.x - w / 2, mid.y - h / 2, w, h),
            Rect(mid.x - w - LABEL_GAP, mid.y - h / 2, w, h),
            Rect(mid.x + LABEL_GAP, mid.y - h / 2, w, h),
            Rect(mid.x - w / 2, mid.y - h - LABEL_GAP, w, h),
            Rect(mid.x - w / 2, mid.y + LABEL_GAP, w, h),
        )
        for rect in candidates:
            if not any(_overlaps(rect, node) for node in nodes):
                return PlacedLabel(rect, block), True
        return PlacedLabel(candidates[0], block), False

    def _plan(self, placed: Mapping[str, Rect], edge: LayoutEdge) -> _Plan:
        """Decide whether ``edge`` is straight, and the sides it attaches to."""
        a, b = placed[edge.source], placed[edge.target]
        if edge.from_side or edge.to_side:
            from_side = edge.from_side or _facing(a, b, _perpendicular(edge.to_side))
            to_side = edge.to_side or _facing(b, a, _perpendicular(from_side))
            return (False, from_side, to_side)
        if max(a.left, b.left) < min(a.right, b.right):
            down = b.center.y > a.center.y
            return (True, *((Side.BOTTOM, Side.TOP) if down else (Side.TOP, Side.BOTTOM)))
        if max(a.top, b.top) < min(a.bottom, b.bottom):
            right = b.center.x > a.center.x
            return (True, *((Side.RIGHT, Side.LEFT) if right else (Side.LEFT, Side.RIGHT)))
        obstacles = [r for k, r in placed.items() if k not in (edge.source, edge.target)]
        horizontal = _facing(a, b, "x")
        vertical = _facing(a, b, "y")
        if _path_crosses(_l_path(a, b, horizontal, _opposite(vertical)), obstacles):
            return (False, vertical, _opposite(horizontal))
        return (False, horizontal, _opposite(vertical))


# (straight, source side, target side)
_Plan = tuple[bool, Side, Side]


def _spread_ports(
    placed: Mapping[str, Rect], edges: Sequence[LayoutEdge], plans: Sequence[_Plan]
) -> dict[tuple[int, str], float]:
    """Spread the route ends that share a node side evenly along it,
    ordered by the position of the other end. Returns coords by (edge, end)."""
    groups: dict[tuple[str, Side], list[tuple[float, int, str]]] = {}
    for i, (edge, (_, source_side, target_side)) in enumerate(zip(edges, plans)):
        ends = (
            (edge.source, source_side, edge.target, "source"),
            (edge.target, target_side, edge.source, "target"),
        )
        for node, side, other, end in ends:
            key = _midpoint_coord(placed[other], side)
            groups.setdefault((node, side), []).append((key, i, end))
    ports: dict[tuple[int, str], float] = {}
    for (node, side), members in groups.items():
        if len(members) < 2:
            continue
        rect = placed[node]
        start, length = (
            (rect.left, rect.w) if side in (Side.TOP, Side.BOTTOM) else (rect.top, rect.h)
        )
        for n, (_, i, end) in enumerate(sorted(members, key=lambda m: (m[0], m[1]))):
            ports[(i, end)] = start + length * (n + 1) / (len(members) + 1)
    return ports
