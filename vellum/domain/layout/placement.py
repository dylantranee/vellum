"""Placement solver: resolves relative constraints into absolute rects."""

from __future__ import annotations

from vellum.domain.layout.errors import BoundaryOverlap, NodeOverlap, SystemOverlap
from vellum.domain.layout.geometry import Rect
from vellum.domain.layout.metrics import BOUNDARY_LABEL_INSET
from vellum.domain.layout.problem import (
    AbsoluteConstraint,
    AlignedConstraint,
    Alignment,
    Axis,
    AxisConstraint,
    Direction,
    DirectionalConstraint,
    LayoutNode,
    LayoutProblem,
)
from vellum.domain.layout.scene import Placements

BOUNDARY_PADDING = 80.0
ROOT_GAP = 80.0


def _effective(node: LayoutNode, axis: Axis) -> AxisConstraint | None:
    """The node's constraint on ``axis``; a lone directional constraint on the
    other axis centers this one on the same target."""
    own, other = (node.x, node.y) if axis is Axis.X else (node.y, node.x)
    if own is not None:
        return own
    if isinstance(other, DirectionalConstraint):
        alignment = Alignment.CENTER if axis is Axis.X else Alignment.MIDDLE
        return AlignedConstraint(alignment, other.target)
    return None


class _Solver:
    def __init__(self, problem: LayoutProblem) -> None:
        self._nodes = {n.id: n for n in problem.nodes}
        self._resolved: dict[tuple[str, Axis], float] = {}
        self.empty: dict[str, Rect] = {}
        x = 0.0
        for n in problem.nodes:
            if n.x is None and n.y is None:
                self._resolved[(n.id, Axis.X)] = x
                self._resolved[(n.id, Axis.Y)] = 0.0
                x += n.size.w + ROOT_GAP
        for b in problem.boundaries:
            if not b.members:
                w = b.text.size.w + 2 * BOUNDARY_LABEL_INSET
                h = b.text.size.h + 2 * BOUNDARY_LABEL_INSET
                self.empty[b.id] = Rect(x, 0.0, w, h)
                x += w + ROOT_GAP

    def rect(self, id: str) -> Rect:
        node = self._nodes[id]
        return Rect(self.coord(id, Axis.X), self.coord(id, Axis.Y), node.size.w, node.size.h)

    def coord(self, id: str, axis: Axis) -> float:
        key = (id, axis)
        if key not in self._resolved:
            self._resolved[key] = self._solve(self._nodes[id], axis)
        return self._resolved[key]

    def _solve(self, node: LayoutNode, axis: Axis) -> float:
        constraint = _effective(node, axis)
        size = node.size.w if axis is Axis.X else node.size.h
        if constraint is None:
            return 0.0
        if isinstance(constraint, DirectionalConstraint):
            target = self.rect(constraint.target)
            d, gap = constraint.direction, constraint.gap
            if d is Direction.RIGHT_OF:
                return target.right + gap
            if d is Direction.LEFT_OF:
                return target.left - gap - size
            if d is Direction.BELOW:
                return target.bottom + gap
            return target.top - gap - size
        if isinstance(constraint, AbsoluteConstraint):
            return constraint.value
        target = self.rect(constraint.target)
        return {
            Alignment.LEFT: target.left,
            Alignment.RIGHT: target.right - size,
            Alignment.CENTER: target.center.x - size / 2,
            Alignment.TOP: target.top,
            Alignment.BOTTOM: target.bottom - size,
            Alignment.MIDDLE: target.center.y - size / 2,
        }[constraint.alignment]


class PlacementSolver:
    def solve(self, problem: LayoutProblem) -> Placements:
        """Raises ``NodeOverlap`` when two nodes intersect, ``BoundaryOverlap``
        when a non-member intersects a boundary, and ``SystemOverlap`` when two
        boundaries intersect."""
        solver = _Solver(problem)
        placed = {n.id: n for n in problem.nodes}
        nodes = {n.id: solver.rect(n.id) for n in problem.nodes}
        ids = list(nodes)
        for j, later in enumerate(ids):
            for earlier in ids[:j]:
                if _overlaps(nodes[later], nodes[earlier]):
                    n, e = placed[later], placed[earlier]
                    at = earlier if not (n.x or n.y) and (e.x or e.y) else later
                    raise NodeOverlap(later, earlier, at)
        boundaries = {
            b.id: _enclose([nodes[m] for m in b.members]) if b.members else solver.empty[b.id]
            for b in problem.boundaries
        }

        def moved(members: tuple[str, ...], area: Rect) -> str | None:
            """The first placed member whose padded box reaches into ``area``."""
            for m in members:
                n = placed[m]
                if (n.x or n.y) and _overlaps(_enclose([nodes[m]]), area):
                    return m
            return None

        laid = problem.boundaries
        for j, boundary in enumerate(laid):
            area = boundaries[boundary.id]
            for id, rect in nodes.items():
                if id not in boundary.members and _overlaps(rect, area):
                    n = placed[id]
                    at = id if n.x or n.y else moved(boundary.members, rect)
                    raise BoundaryOverlap(id, boundary.id, at)
            for earlier in laid[:j]:
                other = boundaries[earlier.id]
                if _overlaps(area, other):
                    at = moved(boundary.members, other) or moved(earlier.members, area)
                    raise SystemOverlap(boundary.id, earlier.id, at)
        return Placements(nodes=nodes, boundaries=boundaries)


def _overlaps(r: Rect, s: Rect) -> bool:
    return r.left < s.right and s.left < r.right and r.top < s.bottom and s.top < r.bottom


def _enclose(rects: list[Rect]) -> Rect:
    """The members' bounding box grown by the boundary padding on every side."""
    left = min(r.left for r in rects) - BOUNDARY_PADDING
    top = min(r.top for r in rects) - BOUNDARY_PADDING
    right = max(r.right for r in rects) + BOUNDARY_PADDING
    bottom = max(r.bottom for r in rects) + BOUNDARY_PADDING
    return Rect(left, top, right - left, bottom - top)
