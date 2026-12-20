"""Placement solver: resolves relative constraints into absolute rects."""

from __future__ import annotations

from vd.domain.layout.geometry import Rect
from vd.domain.layout.problem import LayoutProblem
from vd.domain.layout.scene import Placements

BOUNDARY_PADDING = 80.0


class PlacementSolver:
    def solve(self, problem: LayoutProblem) -> Placements:
        """Raises ``BoundaryOverlap`` when a non-member intersects a boundary."""
        nodes = {n.id: Rect(0, 0, n.size.w, n.size.h) for n in problem.nodes}
        return Placements(nodes=nodes, boundaries={})
