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
