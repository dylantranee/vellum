"""Arrows that leave one side of a box and turn the same way are nested, so none crosses another."""

import pytest

from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def crossings(routes):
    parts = [list(zip(r.points, r.points[1:])) for r in routes]
    return [
        (i, j)
        for i, one in enumerate(parts)
        for j, other in enumerate(parts)
        if i < j
        for p, q in one
        for a, b in other
        if (p.x == q.x) != (a.x == b.x)
        for (u, v), (l, m) in [((p, q), (a, b)) if p.x == q.x else ((a, b), (p, q))]
        if min(l.x, m.x) < u.x < max(l.x, m.x) and min(u.y, v.y) < l.y < max(u.y, v.y)
    ]


# The far box is the wider one, or the narrower one, so its middle is on either side.
@pytest.mark.parametrize("far_width", [80, 140])
@pytest.mark.parametrize("flip_x", [False, True])
@pytest.mark.parametrize("flip_y", [False, True])
@pytest.mark.parametrize("turned", [False, True])
@pytest.mark.parametrize("inward", [False, True])
def test_two_that_turn_the_same_way_do_not_cross(far_width, flip_x, flip_y, turned, inward):
    boxes = {
        "hub": Rect(-50, -30, 100, 60),
        "near": Rect(250, 130, 110, 60),
        "far": Rect(305 - far_width / 2, 330, far_width, 60),
    }

    def placed(r):
        x = -r.x - r.w if flip_x else r.x
        y = -r.y - r.h if flip_y else r.y
        return Rect(y, x, r.h, r.w) if turned else Rect(x, y, r.w, r.h)

    ends = [("near", "hub") if inward else ("hub", "near"), ("hub", "far")]
    routes = OrthogonalRouter(lambda paragraphs, width: TextBlock((), Size(0, 0))).route(
        {id: placed(r) for id, r in boxes.items()}, [LayoutEdge(a, b) for a, b in ends]
    )

    assert crossings(routes.routes) == []
