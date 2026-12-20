"""OrthogonalRouter: routes avoid nodes other than their ends. When the L
variants both cross a node, try a Z through the midline; when every route
crosses, keep the first and record a warning naming the node."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from vd.domain.layout.geometry import Point, Rect, Side, Size
from vd.domain.layout.problem import LayoutEdge, TextBlock
from vd.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# a centre (50, 25); b centre (350, 230): no overlap on x nor y.
# Horizontal-first L: (100,25) -> (350,25) -> (350,200).
# Vertical-first L:   (50,50) -> (50,230) -> (300,230).
A = Rect(0, 0, 100, 50)
B = Rect(300, 200, 100, 60)
ON_HORIZONTAL_FIRST = Rect(300, 0, 100, 50)  # on y=25 between x 300..400
ON_VERTICAL_FIRST = Rect(0, 200, 100, 60)  # on x=50 between y 200..260


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_a_hinted_route_that_crosses_a_node_keeps_its_sides_and_warns():
    placed = {"a": A, "b": B, "obstacle": ON_HORIZONTAL_FIRST}
    edge = LayoutEdge("a", "b", from_side=Side.RIGHT, to_side=Side.TOP)

    routes = OrthogonalRouter(no_wrap).route(placed, [edge])

    assert routes.routes[0].points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert routes.warnings == ("route of a -> b crosses obstacle",)
