"""OrthogonalRouter: edges sharing a side spread their ports evenly along it,
ordered by the position of the other end."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from vellum.domain.layout.geometry import Point, Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock
from vellum.domain.layout.routing import OrthogonalRouter


def no_wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
    return TextBlock((), Size(0, 0))


# Backend's top runs x 300..420 at y 200; its bottom at y 260.
BACKEND = Rect(300, 200, 120, 60)


def test_two_edges_on_a_top_side_sit_at_one_and_five_sixths_ordered_by_the_other_end():
    # Like TUI -> Backend and Backend -> Redis, both on Backend's top.
    # 1/6 and 5/6 of 300..420 are x 320 (for tui, cx 50) and 400 (for redis, cx 650).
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

    assert from_tui.points == (Point(100, 25), Point(320, 25), Point(320, 200))
    assert to_redis.points == (Point(400, 200), Point(400, 25), Point(600, 25))


def test_a_straight_edge_sharing_only_its_source_side_points_at_the_target_centre():
    # Like Release CLI -> Backend (to=bottom) and Backend -> backend.db, both on
    # Backend's bottom (x 300..420, y 260). release cx 50 -> spread port x 320 (1/6).
    # db's top is not shared and its centre, x 360, lies in the overlap, so the
    # straight edge runs at x 360 rather than at its spread port, x 400 (5/6).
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

    assert from_release.points == (Point(100, 425), Point(320, 425), Point(320, 260))
    assert to_db.points == (Point(360, 260), Point(360, 340))


def test_a_spread_port_outside_the_overlap_is_clamped_so_the_edge_stays_straight():
    # a's bottom runs x 0..300 at y 50. Ports: c (cx -150) -> x 50, b (cx 320) -> x 250.
    # a and b overlap only on x 270..300, and b's centre (320) lies outside it,
    # so b's port is clamped to 270.
    placed = {
        "a": Rect(0, 0, 300, 50),
        "b": Rect(270, 150, 100, 50),
        "c": Rect(-200, 150, 100, 50),
    }
    edges = [LayoutEdge("a", "b"), LayoutEdge("a", "c", from_side=Side.BOTTOM)]

    to_b, to_c = OrthogonalRouter(no_wrap).route(placed, edges).routes

    assert to_b.points == (Point(270, 50), Point(270, 150))
    assert to_c.points == (Point(50, 50), Point(50, 175), Point(-100, 175))


def test_a_straight_edge_points_at_the_target_centre_when_it_lies_in_the_overlap():
    # a's bottom runs x 0..200 at y 50; b (x 120..200, cx 160) sits below it.
    # The overlap is x 120..200, which holds b's centre, so the edge runs at x 160
    # instead of the overlap midpoint (also 160 here) or a spread port.
    # c shares a's bottom, so without the rule a -> b would take a spread port:
    # thirds of 0..200 are x 66.67 (c, cx -50) and 133.33 (b).
    placed = {
        "a": Rect(0, 0, 200, 50),
        "b": Rect(120, 150, 80, 50),
        "c": Rect(-100, 150, 100, 50),
    }
    edges = [LayoutEdge("a", "b"), LayoutEdge("a", "c", from_side=Side.BOTTOM)]

    to_b, _ = OrthogonalRouter(no_wrap).route(placed, edges).routes

    assert to_b.points == (Point(160, 50), Point(160, 150))


def test_ports_on_a_shared_side_spread_evenly_over_its_middle_two_thirds():
    # a's bottom runs x 0..300 at y 50. Three edges leave it, ordered by target cx
    # (m -950, l -150, r 450): ports at 1/6, 1/2 and 5/6 of the side -> x 50, 150, 250.
    placed = {
        "a": Rect(0, 0, 300, 50),
        "l": Rect(-200, 200, 100, 50),
        "m": Rect(-1000, 400, 100, 50),
        "r": Rect(400, 200, 100, 50),
    }
    edges = [
        LayoutEdge("a", "l", from_side=Side.BOTTOM, to_side=Side.RIGHT),
        LayoutEdge("a", "r", from_side=Side.BOTTOM, to_side=Side.LEFT),
        LayoutEdge("a", "m", from_side=Side.BOTTOM, to_side=Side.RIGHT),
    ]

    to_l, to_r, to_m = OrthogonalRouter(no_wrap).route(placed, edges).routes

    assert to_m.points[0] == Point(50, 50)
    assert to_l.points[0] == Point(150, 50)
    assert to_r.points[0] == Point(250, 50)
