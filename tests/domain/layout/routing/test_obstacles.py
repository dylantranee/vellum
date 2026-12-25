from __future__ import annotations

from collections.abc import Sequence

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.grid import crosses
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


def test_a_hinted_route_that_crosses_a_node_keeps_its_sides_and_warns():
    placed = {"a": A, "b": B, "obstacle": ON_HORIZONTAL_FIRST}
    edge = LayoutEdge("a", "b", from_side=Side.RIGHT, to_side=Side.TOP)

    routes = OrthogonalRouter(no_wrap).route(placed, [edge])

    assert routes.routes[0].points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert [(w.message, w.edge) for w in routes.warnings] == [("arrow a -> b crosses 'obstacle'", 0)]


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


def test_when_every_l_and_z_crosses_a_node_it_goes_around():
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

    points = routes.routes[0].points
    assert not any(crosses(p, q, r) for p, q in zip(points, points[1:]) for r in placed.values())
    assert routes.warnings == ()


def test_when_there_is_no_way_around_keep_the_first_l_and_warn():
    placed = {
        "a": A,
        "b": B,
        "n1": Rect(280, 140, 140, 50),
        "n2": Rect(280, 270, 140, 50),
        "n3": Rect(240, 140, 50, 180),
        "n4": Rect(410, 140, 50, 180),
    }

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    assert routes.routes[0].points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert [w.message for w in routes.warnings] == ["arrow a -> b crosses 'n1'"]
