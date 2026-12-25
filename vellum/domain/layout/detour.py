"""Ways around the boxes that stand between the two ends of an arrow."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence

from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.grid import Grid, overlaps
from vellum.domain.layout.paths import (
    LANE_GAP,
    PORT_GAP,
    along,
    grown,
    path_crosses,
    segment,
    simplify,
)

CLEARANCE = 12.0  # from a box it goes past
STUB = 20.0  # the shortest part that ends at a box, so the arrowhead shows
LONGEST_STUB = 38.0  # out of the side of a box, before the way to a lane above or below
LANE_OFFSET = 28.0  # from the box beside a lane, where there is room
MAX_LANES = 24
MAX_OPEN_LANES = 5  # compared; the others are further away
MAX_GOOD_LANES = 3  # likewise, of those with no name or arrow along the way
MAX_ENDS = 3  # ways from a box to a lane
# In px of extra length that is as bad.
BEND = 60.0
CROSSED_ARROW = 40.0
SHARED_LINE = 800.0
CROSSED_OUTLINE = 300.0
COVERED_NAME = 400.0
OFF_CENTRE = 0.3

_End = tuple[float, tuple[Point, ...]]


def _length(points: Sequence[Point]) -> float:
    return sum(abs(q.x - p.x) + abs(q.y - p.y) for p, q in zip(points, points[1:]))


def _flipped(rect: Rect) -> Rect:
    return Rect(rect.y, rect.x, rect.h, rect.w)


def _turned(points: Sequence[Point]) -> tuple[Point, ...]:
    return tuple(Point(p.y, p.x) for p in points)


def _lines_crossed(points: Sequence[Point], area: Rect) -> int:
    count = 0
    for p, q in zip(points, points[1:]):
        if p.y == q.y:
            lo, hi = sorted((p.x, q.x))
            inside, lines = area.top < p.y < area.bottom, (area.left, area.right)
        else:
            lo, hi = sorted((p.y, q.y))
            inside, lines = area.left < p.x < area.right, (area.top, area.bottom)
        count += inside * sum(lo < line < hi for line in lines)
    return count


def _side(at: Point, onward: Point) -> Side:
    if at.y == onward.y:
        return Side.RIGHT if onward.x > at.x else Side.LEFT
    return Side.BOTTOM if onward.y > at.y else Side.TOP


class Detours:
    """``bodies`` are the parts whose left and right sides an arrow can meet."""

    def __init__(
        self,
        boxes: Mapping[str, Rect],
        bodies: Mapping[str, Rect],
        outlines: Sequence[Rect],
        names: Collection[Rect],
    ) -> None:
        self._level = _Lanes(boxes, bodies, outlines, names)
        self._upright = _Lanes(
            {id: _flipped(r) for id, r in boxes.items()},
            {id: _flipped(r) for id, r in bodies.items()},
            [_flipped(r) for r in outlines],
            [_flipped(r) for r in names],
        )

    def add(self, source: str, target: str, points: Sequence[Point]) -> None:
        """An arrow that is already drawn."""
        self._level.add(source, target, points)
        self._upright.add(source, target, _turned(points))

    def find(self, source: str, target: str) -> tuple[tuple[Point, ...], Side, Side] | None:
        """The shortest way that crosses no box, with few bends and little in common with the
        other arrows."""
        level = self._level.best(source, target)
        upright = self._upright.best(source, target, level[0] if level else float("inf"))
        if level is None and upright is None:
            return None
        points = _turned(upright[1]) if upright is not None else level[1]
        return points, _side(points[0], points[1]), _side(points[-1], points[-2])


class _Lanes:
    """The ways whose longest part, the lane, is level."""

    def __init__(
        self,
        boxes: Mapping[str, Rect],
        bodies: Mapping[str, Rect],
        outlines: Sequence[Rect],
        names: Collection[Rect],
    ) -> None:
        self._boxes = boxes
        self._bodies = bodies
        self._outlines = outlines
        self._names = names
        self._near = Grid()
        for id, rect in boxes.items():
            self._near.add(id, grown(rect, CLEARANCE))
        self._arrows = Grid()
        self._ports: dict[tuple[str, Side], list[float]] = {}

    def add(self, source: str, target: str, points: Sequence[Point]) -> None:
        for p, q in zip(points, points[1:]):
            self._arrows.add("", segment(p, q))
        for id, at, onward in ((source, *points[:2]), (target, *points[:-3:-1])):
            side = _side(at, onward)
            coord = at.y if side in (Side.LEFT, Side.RIGHT) else at.x
            self._ports.setdefault((id, side), []).append(coord)

    def best(
        self, source: str, target: str, limit: float = float("inf")
    ) -> tuple[float, tuple[Point, ...]] | None:
        """One that costs less than ``limit``."""
        a, b = self._boxes[source], self._boxes[target]
        nearer, farther = sorted((a, b), key=lambda r: r.right)
        between = nearer.right + LONGEST_STUB, farther.left - LONGEST_STUB
        apart = max(farther.left - nearer.right, 0.0)

        def least(y: float) -> float:
            return apart + sum(max(r.top - y, y - r.bottom, 0.0) for r in (a, b))

        found = None
        open_lanes = good_lanes = 0
        for y in sorted(self._lanes(source, target), key=least):
            if least(y) >= limit or open_lanes == MAX_OPEN_LANES or good_lanes == MAX_GOOD_LANES:
                break
            if between[0] < between[1]:
                middle = Point(between[0], y), Point(between[1], y)
                if not self._is_clear(middle, (source, target)):
                    continue
            starts = self._ends(source, y)
            stops = self._ends(target, y) if starts else []
            open_lanes += bool(stops)
            good = False
            for cost, start in starts:
                for more, stop in stops:
                    total = cost + more + abs(stop[-1].x - start[-1].x)
                    if total >= limit:
                        continue
                    points = simplify((*start, *reversed(stop)))
                    total += BEND * (len(points) - 2)
                    if total >= limit or len(points) < 2:
                        continue
                    lane = (start[-1], stop[-1])
                    if not self._is_clear(lane, (source, target)) or path_crosses(points, (a, b)):
                        continue
                    if along(points, self._outlines):
                        continue
                    flaws = self._shared(lane) + self._outline_cost(points, a, b)
                    good = good or flaws < COVERED_NAME
                    total += flaws
                    if total < limit:
                        limit, found = total, (total, points)
            good_lanes += good
        return found

    def _lanes(self, source: str, target: str) -> list[float]:
        a, b = self._boxes[source], self._boxes[target]
        left, right = min(a.left, b.left), max(a.right, b.right)
        beside = sorted(
            (r.top, r.bottom) for r in self._boxes.values() if r.left < right and left < r.right
        )
        found = {self._bodies[id].center.y for id in (source, target)}
        bottom = beside[0][0] - 4 * LANE_OFFSET
        for top, end in (*beside, (max(e for _, e in beside) + 4 * LANE_OFFSET, 0.0)):
            if top - bottom >= 2 * CLEARANCE:
                middle = (top + bottom) / 2
                found.update((middle, middle - LANE_GAP, middle + LANE_GAP))
            bottom = max(bottom, end)
        for top, end in beside:
            for offset in (LANE_OFFSET, LANE_OFFSET + LANE_GAP, LANE_OFFSET + 2 * LANE_GAP):
                found.update((top - offset, end + offset))
        for area in self._outlines:
            if area.left < right and left < area.right:
                found.update((area.top - LANE_OFFSET, area.bottom + LANE_OFFSET))
        lo, hi = sorted(self._bodies[id].center.y for id in (source, target))
        return sorted(found, key=lambda y: (max(lo - y, y - hi, 0.0), abs(y - (lo + hi) / 2), y))[:MAX_LANES]

    def _ends(self, id: str, y: float) -> list[_End]:
        """What it costs to get from the box to the lane at ``y``, and how."""
        box, body = self._boxes[id], self._bodies[id]
        ways: list[tuple[Point, ...]] = []
        for side, edge, room in (
            (Side.TOP, box.top, box.top - y),
            (Side.BOTTOM, box.bottom, y - box.bottom),
        ):
            if room >= STUB:
                ways += [
                    (Point(x, edge), Point(x, y)) for x in self._free(id, side, body.left, body.right)
                ]
        for side, edge, way in ((Side.LEFT, box.left, -1), (Side.RIGHT, box.right, 1)):
            if body.top + PORT_GAP <= y <= body.bottom - PORT_GAP and self._is_free(id, side, y):
                ways.append((Point(edge, y),))
            for at in self._free(id, side, body.top, body.bottom):
                for out in (LONGEST_STUB - LANE_GAP, LONGEST_STUB):
                    x = edge + way * out
                    ways.append((Point(edge, at), Point(x, at), Point(x, y)))

        def base(points: tuple[Point, ...]) -> float:
            at = points[0]
            off = at.x - body.center.x if at.y in (box.top, box.bottom) else at.y - body.center.y
            return _length(points) + OFF_CENTRE * abs(off)

        ends: list[_End] = []
        for points in sorted(ways, key=base):
            if self._is_clear(points, (id,)) and not path_crosses(points, (box,)):
                ends.append((base(points) + self._shared(points), points))
                if len(ends) == MAX_ENDS:
                    break
        return ends

    def _is_free(self, id: str, side: Side, coord: float) -> bool:
        return all(abs(coord - used) >= PORT_GAP for used in self._ports.get((id, side), ()))

    def _free(self, id: str, side: Side, start: float, stop: float) -> list[float]:
        at = (start + (stop - start) * part for part in (1 / 2, 1 / 3, 2 / 3, 1 / 6, 5 / 6))
        return [coord for coord in at if self._is_free(id, side, coord)][:2]

    def _is_clear(self, points: Sequence[Point], ends: Collection[str]) -> bool:
        return all(id in ends for id in self._near.crossed(points))

    def _shared(self, points: Sequence[Point]) -> float:
        """For the arrows it crosses, and more for those it runs along."""
        cost = 0.0
        for p, q in zip(points, points[1:]):
            part = segment(p, q)
            level = part.h == 0
            for _, other in self._arrows.overlapping(grown(part, LANE_GAP - 1)):
                if (other.h == 0) is level:
                    together = (
                        min(part.right, other.right) - max(part.left, other.left)
                        if level
                        else min(part.bottom, other.bottom) - max(part.top, other.top)
                    )
                    cost += SHARED_LINE if together > 1 else 0.0
                elif overlaps(grown(part, 0.5), grown(other, 0.5)):
                    cost += CROSSED_ARROW
        return cost

    def _outline_cost(self, points: Sequence[Point], a: Rect, b: Rect) -> float:
        cost = COVERED_NAME * sum(path_crosses(points, (name,)) for name in self._names)
        for area in self._outlines:
            needed = _lines_crossed((a.center, Point(b.center.x, a.center.y), b.center), area) % 2
            cost += CROSSED_OUTLINE * (_lines_crossed(points, area) - needed)
        return cost
