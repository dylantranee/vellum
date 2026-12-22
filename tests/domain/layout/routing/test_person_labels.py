"""OrthogonalRouter: the label of an arrow from a person that crosses a boundary
stays outside it."""

from __future__ import annotations

import pytest

from vellum.domain.layout.geometry import Rect, Side, Size
from vellum.domain.layout.problem import (
    Direction,
    DirectionalConstraint,
    LayoutEdge,
    LayoutNode,
    TextBlock,
)
from vellum.domain.layout.routing import OrthogonalRouter


def route(rects, boundary, edge, person="p", label=Size(60, 20), placed=True):
    x = DirectionalConstraint(Direction.RIGHT_OF, "p", 100) if placed else None
    nodes = [
        LayoutNode(id, "k", r.size, "person" if id == person else "box", x=x if id == "b" else None)
        for id, r in rects.items()
    ]
    router = OrthogonalRouter(lambda paragraphs, width: TextBlock((), label))
    return router.route(rects, [edge], [boundary], nodes)


def test_the_label_uses_a_short_outside_part_although_a_longer_one_is_inside():
    # Down from the person at x 100, then 500px to the right inside the boundary.
    rects = {"p": Rect(0, 0, 200, 200), "b": Rect(600, 380, 100, 40)}
    boundary = Rect(-50, 300, 800, 200)

    routes = route(rects, boundary, LayoutEdge("p", "b", ("Uses",), Side.BOTTOM, Side.LEFT))
    [r] = routes.routes

    assert r.label.rect.bottom + 4 <= boundary.top
    assert routes.warnings == ()


def test_a_person_inside_a_boundary_has_the_label_outside_it_too():
    rects = {"p": Rect(0, 0, 200, 200), "b": Rect(600, 100, 100, 80)}
    boundary = Rect(-80, -80, 460, 360)

    [r] = route(rects, boundary, LayoutEdge("p", "b", ("Uses",))).routes

    assert r.label.rect.left - 4 >= boundary.right


def test_other_arrows_keep_the_label_on_the_longest_part():
    rects = {"p": Rect(0, 0, 200, 200), "b": Rect(600, 380, 100, 40)}
    boundary = Rect(-50, 300, 800, 200)

    [r] = route(rects, boundary, LayoutEdge("p", "b", ("Uses",), Side.BOTTOM, Side.LEFT), person=None).routes

    assert r.label.rect.top >= boundary.top


@pytest.mark.parametrize("placed", [True, False])
def test_a_label_with_no_room_outside_goes_inside_and_warns_where_a_gap_was_written(placed):
    # 20px between the person and the boundary.
    rects = {"p": Rect(0, 0, 200, 200), "b": Rect(500, 110, 100, 60)}
    edge = LayoutEdge("p", "b", ("Uses",))

    routes = route(rects, Rect(220, 0, 480, 300), edge, label=Size(90, 20), placed=placed)

    assert routes.routes[0].label.rect.left >= 224
    assert [w.message for w in routes.warnings] == [
        "no room outside the boundary for the label of p -> b"
    ] * placed
