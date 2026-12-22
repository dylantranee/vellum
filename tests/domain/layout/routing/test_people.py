"""OrthogonalRouter: arrows meet what is drawn of a person, and in the columns
of a context view they leave each outer box at its middle."""

from __future__ import annotations

import math

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.metrics import person_body_top, person_height
from vellum.domain.layout.problem import LayoutEdge, LayoutNode, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter

W = 200
H = person_height(W)
BODY = person_body_top(W)


def route(rects, edges, people=(), columns={}):
    nodes = [
        LayoutNode(id, "k", r.size, "person" if id in people else "box", column=columns.get(id))
        for id, r in rects.items()
    ]
    router = OrthogonalRouter(lambda paragraphs, width: TextBlock((), Size(0, 0)))
    return router.route(rects, edges, nodes=nodes).routes


def test_an_arrow_leaves_a_person_at_the_middle_of_the_body():
    middle = (BODY + H) / 2
    rects = {"p": Rect(0, 0, W, H), "b": Rect(500, middle - 30, 100, 60)}

    [r] = route(rects, [LayoutEdge("p", "b")], people={"p"})

    assert r.points == (Point(W, middle), Point(500, middle))


def test_a_box_beside_the_head_is_reached_from_the_body():
    # The box spans y 0..40, beside the head only; the arrow bends up to it.
    rects = {"p": Rect(0, 0, W, H), "b": Rect(500, 0, 100, 40)}

    [r] = route(rects, [LayoutEdge("p", "b")], people={"p"})

    assert r.points == (
        Point(W, pytest.approx((BODY + H) / 2)),
        Point(550, pytest.approx((BODY + H) / 2)),
        Point(550, 40),
    )


def test_arrows_from_above_stop_at_the_head_or_the_shoulder():
    rects = {
        "p": Rect(0, 300, W, H),
        "a": Rect(-300, 0, 100, 50),
        "b": Rect(50, 0, 100, 50),
        "c": Rect(400, 0, 100, 50),
    }
    edges = [LayoutEdge(id, "p", to_side=Side.TOP) for id in "abc"]

    a, b, c = route(rects, edges, people={"p"})

    assert b.points[-1] == Point(100, 300)
    assert a.points[-1].y == c.points[-1].y == pytest.approx(300 + BODY, abs=0.1)


def test_an_arrow_near_a_rounded_corner_reaches_it():
    rects = {"p": Rect(0, 0, W, H), "b": Rect(500, 100, 100, 60), "c": Rect(500, 180, 100, 60)}
    edges = [LayoutEdge("p", id, from_side=Side.RIGHT, to_side=Side.LEFT) for id in "bc"]

    first, second = route(rects, edges, people={"p"})

    # Ports at 1/6 and 5/6 of the 120px body, 20px from its ends; corners have radius 34.8.
    inset = 34.8 - math.sqrt(34.8**2 - 14.8**2)
    assert first.points[0] == Point(pytest.approx(W - inset), pytest.approx(BODY + 20))
    assert second.points[0] == Point(pytest.approx(W - inset), pytest.approx(BODY + 100))


COLUMNS = {"p": 0, "q": 0, "s": 1, "x": 2, "y": 2}


def test_context_arrows_leave_at_the_middle_and_bend_near_the_scope():
    rects = {
        "p": Rect(0, -200, 100, 100),
        "q": Rect(0, 100, 100, 100),
        "s": Rect(330, -60, 100, 120),
        "x": Rect(660, -200, 100, 100),
        "y": Rect(660, 100, 100, 100),
    }
    edges = [LayoutEdge("p", "s"), LayoutEdge("q", "s"), LayoutEdge("s", "x"), LayoutEdge("s", "y")]

    p, q, x, y = route(rects, edges, columns=COLUMNS)

    assert p.points == (Point(100, -150), Point(298, -150), Point(298, -40), Point(330, -40))
    assert q.points == (Point(100, 150), Point(298, 150), Point(298, 40), Point(330, 40))
    assert x.points == (Point(430, -40), Point(462, -40), Point(462, -150), Point(660, -150))
    assert y.points == (Point(430, 40), Point(462, 40), Point(462, 150), Point(660, 150))


def test_context_arrows_on_one_side_do_not_share_or_cross_a_line():
    rects = {f"p{i}": Rect(0, i * 200 - 450, 100, 100) for i in range(5)}
    rects["s"] = Rect(330, -60, 100, 120)
    columns = {**{id: 0 for id in rects}, "s": 1}

    routes = route(rects, [LayoutEdge(f"p{i}", "s") for i in range(5)], columns=columns)

    def segments(r):
        return list(zip(r.points, r.points[1:]))

    for i, r in enumerate(routes):
        for other in routes[i + 1 :]:
            for a, b in segments(r):
                for c, d in segments(other):
                    apart_x = max(a.x, b.x) < min(c.x, d.x) or max(c.x, d.x) < min(a.x, b.x)
                    apart_y = max(a.y, b.y) < min(c.y, d.y) or max(c.y, d.y) < min(a.y, b.y)
                    assert apart_x or apart_y


def test_a_small_step_between_columns_is_a_straight_line():
    rects = {"p": Rect(0, 0, 100, 100), "s": Rect(330, -12, 100, 100)}

    [r] = route(rects, [LayoutEdge("p", "s")], columns=COLUMNS)

    assert r.points == (Point(100, 50), Point(330, 50))


def test_a_context_arrow_between_level_boxes_is_straight_though_the_side_is_shared():
    rects = {
        "p": Rect(0, -50, 100, 100),
        "q": Rect(0, 200, 100, 100),
        "s": Rect(330, -60, 100, 120),
    }

    p, q = route(rects, [LayoutEdge("p", "s"), LayoutEdge("q", "s")], columns=COLUMNS)

    assert p.points == (Point(100, 0), Point(330, 0))
    assert q.points[-1] == Point(330, 40)


def test_context_labels_sit_beside_the_outer_box_clear_of_every_bend():
    rects = {f"p{i}": Rect(0, i * 200 - 450, 100, 100) for i in range(5)}
    rects["s"] = Rect(330, -60, 100, 120)
    nodes = [LayoutNode(id, "k", r.size, column=0 if id != "s" else 1) for id, r in rects.items()]
    edges = [LayoutEdge(f"p{i}", "s", ("Uses",)) for i in range(5)]
    router = OrthogonalRouter(lambda paragraphs, width: TextBlock((), Size(100, 20)))

    routes = router.route(rects, edges, nodes=nodes).routes

    bends = min(p.x for r in routes for p in r.points[1:-1])
    for r in routes:
        assert r.label.rect.center.y == r.points[0].y
        assert r.points[0].x < r.label.rect.left and r.label.rect.right < bends


def test_a_small_step_moves_the_outer_end_instead():
    # Two arrows share the scope's side at y 170 and 230; q's middle is 10px off its port.
    rects = {
        "p": Rect(0, 100, 100, 20),
        "q": Rect(0, 190, 100, 100),
        "s": Rect(330, 155, 100, 90),
    }

    _, q = route(rects, [LayoutEdge("p", "s"), LayoutEdge("q", "s")], columns=COLUMNS)

    assert len(q.points) == 2


def test_a_step_too_small_to_see_is_straight_beside_crowded_ports():
    rects = {f"p{i}": Rect(0, i * 200 - 450, 100, 100) for i in range(5)}
    rects["s"] = Rect(330, -30, 100, 60)
    columns = {**{id: 0 for id in rects}, "s": 1}
    edges = [LayoutEdge(f"p{i}", "s") for i in (0, 0, 1, 2, 3, 4)]

    routes = route(rects, edges, columns=columns)

    # p2's middle is at y 0; six ports 8px apart put its own at y 4.
    assert routes[3].points == (Point(100, 4), Point(330, 4))
