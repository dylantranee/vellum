"""OrthogonalRouter: edges sharing a side spread their ports evenly along it,
ordered by the position of the other end."""

from __future__ import annotations

from collections.abc import Sequence

from vd.domain.layout.geometry import Point, Rect, Side, Size
from vd.domain.layout.problem import LayoutEdge, TextBlock
from vd.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# Backend's top runs x 300..420 at y 200; its bottom at y 260.
BACKEND = Rect(300, 200, 120, 60)


def test_two_edges_on_a_top_side_split_it_in_thirds_ordered_by_the_other_end():
    # Like TUI -> Backend and Backend -> Redis, both on Backend's top.
    # Thirds of 300..420 are x 340 (for tui, cx 50) and 380 (for redis, cx 650).
    placed = {
        "backend": BACKEND,
        "tui": Rect(0, 0, 100, 50),
        "redis": Rect(600, 0, 100, 50),
    }
    edges = [
        LayoutEdge("backend", "redis", from_side=Side.TOP, to_side=Side.LEFT),
        LayoutEdge("tui", "backend", from_side=Side.RIGHT, to_side=Side.TOP),
    ]

    to_redis, from_tui = OrthogonalRouter(no_wrap).route(placed, edges).routes

    assert from_tui.points == (Point(100, 25), Point(340, 25), Point(340, 200))
    assert to_redis.points == (Point(380, 200), Point(380, 25), Point(600, 25))


def test_a_straight_edge_sharing_a_side_takes_its_spread_port_at_both_ends():
    # Like Release CLI -> Backend (to=bottom) and Backend -> backend.db, both on
    # Backend's bottom (x 300..420, y 260). release cx 50 -> x 340; db cx 360 -> x 380.
    placed = {
        "backend": BACKEND,
        "release": Rect(0, 400, 100, 50),
        "db": Rect(300, 340, 120, 60),
    }
    edges = [
        LayoutEdge("backend", "db"),
        LayoutEdge("release", "backend", from_side=Side.RIGHT, to_side=Side.BOTTOM),
    ]

    to_db, from_release = OrthogonalRouter(no_wrap).route(placed, edges).routes

    assert from_release.points == (Point(100, 425), Point(340, 425), Point(340, 260))
    assert to_db.points == (Point(380, 260), Point(380, 340))
