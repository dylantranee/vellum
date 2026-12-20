"""OrthogonalRouter: from/to side hints force the attachment sides."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


def test_from_top_to_left_hints_route_up_then_right():
    # Like Backend -> Redis: the source sits below-left of the target.
    # a centre (50, 230), b centre (350, 25).
    placed = {"a": Rect(0, 200, 100, 60), "b": Rect(300, 0, 100, 50)}
    edge = LayoutEdge("a", "b", from_side=Side.TOP, to_side=Side.LEFT)

    routes = OrthogonalRouter(no_wrap).route(placed, [edge])

    assert routes.routes[0].points == (Point(50, 200), Point(50, 25), Point(300, 25))


# a centre (50, 25); b centre (350, 230). Unhinted this routes right-then-down.
A = Rect(0, 0, 100, 50)
B = Rect(300, 200, 100, 60)


def test_from_hint_alone_enters_the_target_on_the_perpendicular_side_facing_the_source():
    edge = LayoutEdge("a", "b", from_side=Side.BOTTOM)

    routes = OrthogonalRouter(no_wrap).route({"a": A, "b": B}, [edge])

    assert routes.routes[0].points == (Point(50, 50), Point(50, 230), Point(300, 230))


def test_to_hint_alone_leaves_the_source_on_the_perpendicular_side_facing_the_target():
    edge = LayoutEdge("b", "a", to_side=Side.RIGHT)

    routes = OrthogonalRouter(no_wrap).route({"a": A, "b": B}, [edge])

    assert routes.routes[0].points == (Point(350, 200), Point(350, 25), Point(100, 25))


def test_opposite_side_hints_route_a_z_through_the_midline():
    # Leave a's right (100, 25), enter b's left (300, 230); midline x 200.
    edge = LayoutEdge("a", "b", from_side=Side.RIGHT, to_side=Side.LEFT)

    routes = OrthogonalRouter(no_wrap).route({"a": A, "b": B}, [edge])

    assert routes.routes[0].points == (
        Point(100, 25),
        Point(200, 25),
        Point(200, 230),
        Point(300, 230),
    )


def test_same_side_hints_route_a_u_20px_outside_that_side():
    # Stacked nodes, both left sides at x 0: run out to x -20 and back.
    placed = {"a": Rect(0, 0, 100, 50), "b": Rect(0, 150, 100, 50)}
    edge = LayoutEdge("a", "b", from_side=Side.LEFT, to_side=Side.LEFT)

    routes = OrthogonalRouter(no_wrap).route(placed, [edge])

    assert routes.routes[0].points == (
        Point(0, 25),
        Point(-20, 25),
        Point(-20, 175),
        Point(0, 175),
    )
