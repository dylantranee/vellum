"""OrthogonalRouter: straight routes when the rects overlap on an axis."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.domain.layout.geometry import Point, Rect, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


def test_vertical_straight_route_points_at_the_target_centre_inside_the_x_overlap():
    # a spans x 0..100, b spans x 40..140 -> overlap 40..100 holds b's centre, x 90.
    placed = {"a": Rect(0, 0, 100, 50), "b": Rect(40, 150, 100, 50)}

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    (route,) = routes.routes
    assert (route.source, route.target) == ("a", "b")
    assert route.points == (Point(90, 50), Point(90, 150))


def test_horizontal_straight_route_runs_through_the_middle_of_the_y_overlap():
    # a spans y 0..80, b spans y 40..120 -> overlap 40..80, midpoint 60.
    # b's centre, y 80, is on the overlap's edge, not inside it, so the midpoint is used.
    placed = {"a": Rect(0, 0, 100, 80), "b": Rect(200, 40, 100, 80)}

    routes = OrthogonalRouter(no_wrap).route(placed, [LayoutEdge("a", "b")])

    assert routes.routes[0].points == (Point(100, 60), Point(200, 60))


def test_straight_routes_leave_from_the_side_facing_the_target():
    # b sits above a (x overlap 40..100 holds b's centre, x 90);
    # c sits left of a (y overlap 300..350 holds c's centre, y 315).
    placed = {
        "a": Rect(0, 300, 100, 50),
        "b": Rect(40, 100, 100, 50),
        "c": Rect(-300, 280, 100, 70),
    }

    routes = OrthogonalRouter(no_wrap).route(
        placed, [LayoutEdge("a", "b"), LayoutEdge("a", "c")]
    )

    up, left = routes.routes
    assert up.points == (Point(90, 300), Point(90, 150))
    assert left.points == (Point(0, 315), Point(-200, 315))
