import pytest

from vd.domain.layout.geometry import Rect, Size
from vd.domain.layout.placement import PlacementSolver
from vd.domain.layout.problem import (
    AlignedConstraint,
    Alignment,
    Direction,
    DirectionalConstraint,
    LayoutNode,
    LayoutProblem,
)


def node(id, w, h, x=None, y=None):
    return LayoutNode(id=id, kind="container", size=Size(w, h), x=x, y=y)


def solve(*nodes):
    return PlacementSolver().solve(LayoutProblem(nodes=nodes)).nodes


def test_unconstrained_nodes_flow_left_to_right_with_a_root_gap():
    placed = solve(node("a", 100, 50), node("b", 60, 40))

    assert placed["a"] == Rect(0, 0, 100, 50)
    # a ends at x=100; the root gap is 80, so b starts at 180, top-aligned.
    assert placed["b"] == Rect(180, 0, 60, 40)
