"""OrthogonalRouter: L routes when the rects overlap on neither axis."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.domain.layout.geometry import Point, Rect, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# a centre (50, 25); b centre (350, 230): no overlap on x nor y.
A = Rect(0, 0, 100, 50)
B = Rect(300, 200, 100, 60)


def test_l_route_leaves_horizontally_and_enters_the_target_from_above():
    routes = OrthogonalRouter(no_wrap).route({"a": A, "b": B}, [LayoutEdge("a", "b")])

    (route,) = routes.routes
    assert route.points == (Point(100, 25), Point(350, 25), Point(350, 200))
    assert route.bends == 1


def test_l_route_towards_the_upper_left_leaves_left_and_enters_from_below():
    routes = OrthogonalRouter(no_wrap).route({"a": A, "b": B}, [LayoutEdge("b", "a")])

    assert routes.routes[0].points == (Point(300, 230), Point(50, 230), Point(50, 50))


def test_l_route_goes_vertical_first_when_the_horizontal_leg_would_cross_a_node():
    # The obstacle sits on y=25 between x 300..400, right where the
    # horizontal-first leg (100,25)->(350,25) would run.
    placed = {"a": A, "b": B, "obstacle": Rect(300, 0, 100, 50)}

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    assert routes.routes[0].points == (Point(50, 50), Point(50, 230), Point(300, 230))
