"""OrthogonalRouter: routes avoid nodes other than their ends. When the L
variants both cross a node, try a Z through the midline; when every route
crosses, keep the first and record a warning naming the node."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# a centre (50, 25); b centre (350, 230): no overlap on x nor y.
# Horizontal-first L: (100,25) -> (350,25) -> (350,200).
# Vertical-first L:   (50,50) -> (50,230) -> (300,230).
A = Rect(0, 0, 100, 50)
B = Rect(300, 200, 100, 60)
ON_HORIZONTAL_FIRST = Rect(300, 0, 100, 50)  # on y=25 between x 300..400
ON_VERTICAL_FIRST = Rect(0, 200, 100, 60)  # on x=50 between y 200..260


@pytest.mark.xfail(strict=True, reason="red")
def test_a_hinted_route_that_crosses_a_node_keeps_its_sides_and_warns():
    placed = {"a": A, "b": B, "obstacle": ON_HORIZONTAL_FIRST}
    edge = LayoutEdge("a", "b", from_side=Side.RIGHT, to_side=Side.TOP)

    routes = OrthogonalRouter(no_wrap).route(placed, [edge])

    assert routes.routes[0].points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert [(w.message, w.edge) for w in routes.warnings] == [("arrow a -> b crosses obstacle", 0)]


def test_when_both_l_routes_cross_a_node_route_a_z_through_the_vertical_midline():
    # The gap between a (right 100) and b (left 300) has its midline at x 200.
    # (100,25) -> (200,25) -> (200,230) -> (300,230) clears both obstacles.
    placed = {
        "a": A,
        "b": B,
        "n1": ON_HORIZONTAL_FIRST,
        "n2": ON_VERTICAL_FIRST,
    }

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    route = routes.routes[0]
    assert route.points == (Point(100, 25), Point(200, 25), Point(200, 230), Point(300, 230))
    assert route.bends == 2
    assert routes.warnings == ()


@pytest.mark.xfail(strict=True, reason="red")
def test_when_every_route_crosses_a_node_keep_the_first_l_and_warn():
    # A third node on the midlines blocks both Z routes: x=200 between y 25..230
    # and y=125 between x 50..350.
    placed = {
        "a": A,
        "b": B,
        "n1": ON_HORIZONTAL_FIRST,
        "n2": ON_VERTICAL_FIRST,
        "n3": Rect(150, 100, 100, 50),
    }

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    assert routes.routes[0].points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert [(w.message, w.edge) for w in routes.warnings] == [("arrow a -> b crosses n1", 0)]
