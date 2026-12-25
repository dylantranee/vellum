"""A straight arrow that would meet a box near a corner bends to its middle instead."""

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter

HUB = Rect(0, 0, 200, 140)
UPPER = Rect(500, -110, 200, 140)  # faces the hub on y 0..30
LOWER = Rect(500, 110, 200, 140)  # faces it on y 110..140


def route(boxes, edges):
    return OrthogonalRouter(lambda paragraphs, width: TextBlock((), Size(0, 0))).route(boxes, edges)


def flipped(r):
    return Rect(r.y, r.x, r.h, r.w)


@pytest.mark.parametrize("turned", [False, True])
def test_two_that_lie_above_and_below_are_met_in_the_middle(turned):
    boxes = {"hub": HUB, "up": UPPER, "low": LOWER}
    if turned:
        boxes = {id: flipped(r) for id, r in boxes.items()}

    to_up, to_low = route(boxes, [LayoutEdge("hub", "up"), LayoutEdge("hub", "low")]).routes

    for arrow, id in ((to_up, "up"), (to_low, "low")):
        end, middle = arrow.points[-1], boxes[id].center
        assert (end.x if turned else end.y) == (middle.x if turned else middle.y)
        assert arrow.bends == 2
    # Their upright parts share a line, but not a stretch of it.
    assert to_up.points[1:3] != to_low.points[1:3]


def test_several_on_one_side_bend_apart():
    boxes = {"hub": Rect(0, 0, 200, 300), "a": Rect(500, -160, 200, 180), "c": Rect(500, 280, 200, 140)}
    routes = route(boxes, [LayoutEdge("hub", "a"), LayoutEdge("hub", "c"), LayoutEdge("a", "hub")]).routes

    uprights = [(r.points[1].x, sorted((r.points[1].y, r.points[2].y))) for r in routes if r.bends == 2]
    for i, (x, (top, bottom)) in enumerate(uprights):
        for other, (low, high) in uprights[:i]:
            assert abs(x - other) >= 10 or bottom <= low or high <= top


def test_one_that_meets_the_inner_part_stays_straight():
    boxes = {"hub": HUB, "box": Rect(500, 60, 200, 140)}  # they share y 60..140

    [arrow] = route(boxes, [LayoutEdge("hub", "box")]).routes

    assert arrow.bends == 0


def test_it_stays_straight_when_the_bend_would_cross_a_box():
    boxes = {"hub": HUB, "up": UPPER, "wall": Rect(230, -150, 240, 140)}

    [arrow] = route(boxes, [LayoutEdge("hub", "up")]).routes

    assert arrow.points == (Point(200, 15), Point(500, 15))


def test_it_stays_straight_when_the_boxes_are_too_close_to_bend():
    boxes = {"hub": HUB, "up": Rect(230, -110, 200, 140)}

    [arrow] = route(boxes, [LayoutEdge("hub", "up")]).routes

    assert arrow.bends == 0


def test_chosen_sides_stay_as_they_are():
    edge = LayoutEdge("hub", "up", from_side=Side.RIGHT, to_side=Side.LEFT)

    [arrow] = route({"hub": HUB, "up": UPPER}, [edge]).routes

    assert arrow.points[-1].y == UPPER.center.y


@pytest.mark.parametrize("inward", [False, True])
def test_it_bends_beside_the_box_inside_an_outline(inward):
    ends = ("up", "hub") if inward else ("hub", "up")
    # The far box faces a corner of the other one either way.
    boxes = {"hub": HUB, "up": UPPER}
    routes = OrthogonalRouter(lambda paragraphs, width: TextBlock((), Size(0, 0))).route(
        boxes, [LayoutEdge(*ends)], boundaries=[Rect(-80, -80, 360, 300)]
    )

    [arrow] = routes.routes
    assert arrow.points[1].x == HUB.right + 32
