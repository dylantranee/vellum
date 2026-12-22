"""OrthogonalRouter: forced sides that face away go around the boxes, 20 px clear."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# b sits right of a with a 100 px gap, on the same row.
A = Rect(0, 0, 100, 50)
B = Rect(200, 0, 100, 50)

OUTWARD = {
    Side.TOP: (0, -1),
    Side.BOTTOM: (0, 1),
    Side.LEFT: (-1, 0),
    Side.RIGHT: (1, 0),
}


def _on(point: Point, rect: Rect, side: Side) -> bool:
    if side is Side.TOP:
        return point.y == rect.top and rect.left <= point.x <= rect.right
    if side is Side.BOTTOM:
        return point.y == rect.bottom and rect.left <= point.x <= rect.right
    if side is Side.LEFT:
        return point.x == rect.left and rect.top <= point.y <= rect.bottom
    return point.x == rect.right and rect.top <= point.y <= rect.bottom


def _direction(p: Point, q: Point) -> tuple[int, int]:
    def sign(v: float) -> int:
        return (v > 0) - (v < 0)

    return sign(q.x - p.x), sign(q.y - p.y)


def _enters(points: Sequence[Point], rect: Rect) -> bool:
    return any(
        min(p.x, q.x) < rect.right
        and max(p.x, q.x) > rect.left
        and min(p.y, q.y) < rect.bottom
        and max(p.y, q.y) > rect.top
        for p, q in zip(points, points[1:])
    )


def _route(from_side: Side, to_side: Side, b: Rect = B):
    edge = LayoutEdge("a", "b", from_side=from_side, to_side=to_side)
    return OrthogonalRouter(no_wrap).route({"a": A, "b": b}, [edge])


_ALREADY_CLEAR = {
    (Side.TOP, Side.TOP),
    (Side.BOTTOM, Side.BOTTOM),
    (Side.RIGHT, Side.LEFT),
}


@pytest.mark.parametrize(
    ("from_side", "to_side"),
    [
        pytest.param(
            f,
            t,
            marks=()
            if (f, t) in _ALREADY_CLEAR
            else pytest.mark.xfail(strict=True, reason="forced sides run through the boxes"),
        )
        for f in Side
        for t in Side
    ],
)
def test_forced_sides_leave_and_enter_from_outside_without_crossing_either_box(
    from_side, to_side
):
    routes = _route(from_side, to_side)

    points = routes.routes[0].points
    assert _on(points[0], A, from_side)
    assert _on(points[-1], B, to_side)
    assert _direction(points[0], points[1]) == OUTWARD[from_side]
    dx, dy = OUTWARD[to_side]
    assert _direction(points[-2], points[-1]) == (-dx, -dy)
    assert not _enters(points, A)
    assert not _enters(points, B)
    assert routes.warnings == ()


@pytest.mark.xfail(strict=True, reason="forced sides run through the boxes")
def test_left_to_right_goes_over_the_top_20px_clear_of_both_boxes():
    routes = _route(Side.LEFT, Side.RIGHT)

    assert routes.routes[0].points == (
        Point(0, 25),
        Point(-20, 25),
        Point(-20, -20),
        Point(320, -20),
        Point(320, 25),
        Point(300, 25),
    )


@pytest.mark.xfail(strict=True, reason="own endpoints are skipped in the crossing check")
def test_a_forced_route_that_cannot_avoid_its_target_warns_naming_it():
    # 10 px apart: the 20 px stub out of a's right side lands inside b.
    routes = _route(Side.RIGHT, Side.RIGHT, b=Rect(110, 0, 100, 50))

    assert [w.message for w in routes.warnings] == ["arrow a -> b crosses b"]
