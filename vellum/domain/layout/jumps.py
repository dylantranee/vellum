"""Where a level part of an arrow hops over the upright parts of others."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.grid import Grid
from vellum.domain.layout.metrics import ARROWHEAD, JUMP_RADIUS
from vellum.domain.layout.paths import segment
from vellum.domain.layout.scene import Jump

TIGHTEST_BEND = 6.0  # beside a jump
SHORTEST_BETWEEN = 6.0  # of the line between two jumps; closer ones are one


def find_jumps(paths: Sequence[Sequence[Point]]) -> list[tuple[Jump, ...]]:
    """By arrow, in the order of its points. A crossing too near a bend or an end has none."""
    upright = Grid()
    for i, points in enumerate(paths):
        for p, q in zip(points, points[1:]):
            if p.x == q.x:
                upright.add(str(i), segment(p, q))
    return [
        tuple(
            jump
            for n, (p, q) in enumerate(zip(points, points[1:]))
            if p.y == q.y
            for jump in _along(p, q, _room(points, n), str(i), upright)
        )
        for i, points in enumerate(paths)
    ]


def jump_rect(jump: Jump) -> Rect:
    return Rect(jump.left, jump.y - JUMP_RADIUS, jump.right - jump.left, JUMP_RADIUS)


def _room(points: Sequence[Point], part: int) -> tuple[float, float]:
    """What the part leaves to its start and its end."""
    return (
        TIGHTEST_BEND if part > 0 else 0.0,
        TIGHTEST_BEND if part < len(points) - 2 else ARROWHEAD,
    )


def _along(
    p: Point, q: Point, room: tuple[float, float], own: str, upright: Grid
) -> list[Jump]:
    forward = p.x < q.x
    before, after = room if forward else room[::-1]
    lo, hi = min(p.x, q.x) + before, max(p.x, q.x) - after
    crossed = sorted(
        {
            other.x
            for id, other in upright.overlapping(segment(p, q))
            if id != own and lo + JUMP_RADIUS <= other.x <= hi - JUMP_RADIUS
        }
    )
    jumps: list[Jump] = []
    for x in crossed:
        left, right = x - JUMP_RADIUS, x + JUMP_RADIUS
        if jumps and left - jumps[-1].right < SHORTEST_BETWEEN:
            left = jumps.pop().left
        jumps.append(Jump(left, right, p.y))
    return jumps if forward else jumps[::-1]
