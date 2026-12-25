"""Ways around the boxes that stand between the two ends of an arrow."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from functools import cached_property

from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.paths import (
    LANE_GAP,
    PORT_GAP,
    along,
    grown,
    path_crosses,
    simplify,
)

CLEARANCE = 12.0  # from a box it goes past
STUB = 20.0  # the shortest part that ends at a box, so the arrowhead shows
LONGEST_STUB = 38.0  # out of the side of a box, before the way to a lane above or below
LANE_OFFSET = 28.0  # from the box beside a lane, where there is room
MAX_LANES = 24
MAX_OPEN_LANES = 5  # compared above, between and below the boxes; the others are further away
MAX_GOOD_LANES = 3  # likewise, of those with no name or arrow along the way
MAX_ENDS = 3  # ways from a box to a lane
# In px of extra length that is as bad.
BEND = 60.0
CROSSED_ARROW = 100.0
SHARED_LINE = 800.0
CROSSED_OUTLINE = 300.0
COVERED_NAME = 400.0
OFF_CENTRE = 1.2  # so an arrow goes the longer way to the middle of a side

_Interval = tuple[float, float]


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


class _Line:
    """What an arrow meets on one endless level or upright line, by where along it."""

    def __init__(
        self,
        boxes: Sequence[tuple[str, float, float]],
        beside: Sequence[_Interval],
        across: Sequence[float],
    ) -> None:
        self._boxes = boxes
        self._beside = beside
        self._across = across

    def is_clear(self, p: float, q: float, ends: Collection[str]) -> bool:
        """Of boxes other than ``ends``."""
        lo, hi = (p, q) if p < q else (q, p)
        for id, start, stop in self._boxes:
            if lo < stop and start < hi and id not in ends:
                return False
        return True

    def shared(self, p: float, q: float) -> float:
        """For the arrows it crosses, and more for those it runs along."""
        lo, hi = (p, q) if p < q else (q, p)
        cost = 0.0
        for start, stop in self._beside:
            if min(hi, stop) - max(lo, start) > 1:
                cost += SHARED_LINE
        for at in self._across:
            if lo - 1 < at < hi + 1:
                cost += CROSSED_ARROW
        return cost


class _Lines:
    """The lines of one direction. An interval is where along them a box or arrow is, a coord
    which line it is on."""

    def __init__(self, boxes: Sequence[tuple[str, _Interval, _Interval]]) -> None:
        """``boxes`` by id, with where they are along the lines and which lines they meet."""
        self._boxes = boxes
        self._beside: list[tuple[float, _Interval]] = []
        self._across: list[tuple[float, _Interval]] = []
        self._met: dict[float, list[tuple[str, float, float]]] = {}
        self._found: dict[float, _Line] = {}

    def add_beside(self, coord: float, interval: _Interval) -> None:
        self._beside.append((coord, interval))
        self._found.clear()

    def add_across(self, at: float, interval: _Interval) -> None:
        self._across.append((at, interval))
        self._found.clear()

    def at(self, coord: float) -> _Line:
        line = self._found.get(coord)
        if line is None:
            boxes = self._met.get(coord)
            if boxes is None:
                boxes = self._met[coord] = [
                    (id, *along) for id, along, (lo, hi) in self._boxes if lo < coord < hi
                ]
            near = LANE_GAP - 1
            line = self._found[coord] = _Line(
                boxes,
                [span for other, span in self._beside if coord - near < other < coord + near],
                [at for at, (lo, hi) in self._across if lo - 1 < coord < hi + 1],
            )
        return line


class _Lanes:
    """The ways whose longest part, the lane, is level."""

    def __init__(
        self,
        boxes: Mapping[str, Rect],
        bodies: Mapping[str, Rect],
        outlines: Sequence[Rect],
        names: Collection[Rect],
    ) -> None:
        self.boxes = boxes
        self.bodies = bodies
        self._outlines = outlines
        self._names = names
        near = [(id, grown(rect, CLEARANCE)) for id, rect in boxes.items()]
        self.level = _Lines([(id, (r.left, r.right), (r.top, r.bottom)) for id, r in near])
        self.upright = _Lines([(id, (r.top, r.bottom), (r.left, r.right)) for id, r in near])
        self._ports: dict[tuple[str, Side], list[float]] = {}

    def add(self, source: str, target: str, points: Sequence[Point]) -> None:
        for p, q in zip(points, points[1:]):
            if p.y == q.y:
                span = min(p.x, q.x), max(p.x, q.x)
                self.level.add_beside(p.y, span)
                self.upright.add_across(p.y, span)
            else:
                span = min(p.y, q.y), max(p.y, q.y)
                self.upright.add_beside(p.x, span)
                self.level.add_across(p.x, span)
        for id, at, onward in ((source, *points[:2]), (target, *points[:-3:-1])):
            side = _side(at, onward)
            coord = at.y if side in (Side.LEFT, Side.RIGHT) else at.x
            self._ports.setdefault((id, side), []).append(coord)

    def best(
        self, source: str, target: str, limit: float = float("inf")
    ) -> tuple[float, tuple[Point, ...]] | None:
        """One that costs less than ``limit``."""
        a, b = self.boxes[source], self.boxes[target]
        nearer, farther = sorted((a, b), key=lambda r: r.right)
        between = nearer.right + LONGEST_STUB, farther.left - LONGEST_STUB
        apart = max(farther.left - nearer.right, 0.0)

        def least(y: float) -> float:
            return apart + sum(max(r.top - y, y - r.bottom, 0.0) for r in (a, b))

        leaving, arriving = _Ends(self, source), _Ends(self, target)
        ends = source, target
        needed = [
            _lines_crossed((a.center, Point(b.center.x, a.center.y), b.center), area) % 2
            for area in self._outlines
        ]
        found = None
        top, bottom = sorted(self.bodies[id].center.y for id in ends)
        open_lanes, good_lanes = [0, 0, 0], [0, 0, 0]
        for y in sorted(self._lanes(source, target), key=least):
            if least(y) >= limit:
                break
            where = (y > top) + (y > bottom)
            if open_lanes[where] == MAX_OPEN_LANES or good_lanes[where] == MAX_GOOD_LANES:
                continue
            line = self.level.at(y)
            if between[0] < between[1] and not line.is_clear(*between, ends):
                continue
            starts = leaving.to(y)
            stops = arriving.to(y) if starts else []
            open_lanes[where] += bool(stops)
            within = [(r.left, r.right) for r in (a, b) if r.top < y < r.bottom]
            good = False
            for start in starts:
                for stop in stops:
                    length = start.length + stop.length + abs(stop.x - start.x)
                    if length >= limit or not line.is_clear(start.x, stop.x, ends):
                        continue
                    lo, hi = min(start.x, stop.x), max(start.x, stop.x)
                    if any(lo < right and left < hi for left, right in within):
                        continue
                    total = length + start.flaws + stop.flaws
                    if total >= limit:
                        continue
                    points = simplify((*start.points, *reversed(stop.points)))
                    total += BEND * (len(points) - 2)
                    if total >= limit or len(points) < 2 or along(points, self._outlines):
                        continue
                    flaws = line.shared(start.x, stop.x) + self._outline_cost(points, needed)
                    good = good or flaws < COVERED_NAME
                    total += flaws
                    if total < limit:
                        limit, found = total, (total, points)
            good_lanes[where] += good
        return found

    def _lanes(self, source: str, target: str) -> list[float]:
        a, b = self.boxes[source], self.boxes[target]
        left, right = min(a.left, b.left), max(a.right, b.right)
        beside = sorted(
            (r.top, r.bottom) for r in self.boxes.values() if r.left < right and left < r.right
        )
        found = {self.bodies[id].center.y for id in (source, target)}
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
        lo, hi = sorted(self.bodies[id].center.y for id in (source, target))
        return sorted(found, key=lambda y: (max(lo - y, y - hi, 0.0), abs(y - (lo + hi) / 2), y))[:MAX_LANES]

    def is_free(self, id: str, side: Side, coord: float) -> bool:
        return all(abs(coord - used) >= PORT_GAP for used in self._ports.get((id, side), ()))

    def free(self, id: str, side: Side, start: float, stop: float) -> list[float]:
        at = (start + (stop - start) * part for part in (1 / 2, 1 / 3, 2 / 3, 1 / 6, 5 / 6))
        return [coord for coord in at if self.is_free(id, side, coord)][:2]

    def _outline_cost(self, points: Sequence[Point], needed: Sequence[int]) -> float:
        cost = COVERED_NAME * sum(path_crosses(points, (name,)) for name in self._names)
        for area, least in zip(self._outlines, needed):
            cost += CROSSED_OUTLINE * (_lines_crossed(points, area) - least)
        return cost


class _End:
    """A way from a box to a lane, which it meets at ``x``."""

    def __init__(self, lanes: _Lanes, length: float, points: tuple[Point, ...]) -> None:
        self._lanes = lanes
        self.length = length
        self.points = points
        self.x = points[-1].x

    @cached_property
    def flaws(self) -> float:
        cost = 0.0
        for p, q in zip(self.points, self.points[1:]):
            if p.y == q.y:
                cost += self._lanes.level.at(p.y).shared(p.x, q.x)
            else:
                cost += self._lanes.upright.at(p.x).shared(p.y, q.y)
        return cost


class _Ends:
    """The ways from one box to any lane."""

    def __init__(self, lanes: _Lanes, id: str) -> None:
        self._lanes = lanes
        self._ids = (id,)
        self._id = id
        box, body = lanes.boxes[id], lanes.bodies[id]
        self._body = body
        centre = body.center
        self._over: list[tuple[Side, float, list[tuple[float, float]]]] = []
        for side, edge in ((Side.TOP, box.top), (Side.BOTTOM, box.bottom)):
            ports = lanes.free(id, side, body.left, body.right)
            self._over.append((side, edge, [(x, OFF_CENTRE * abs(x - centre.x)) for x in ports]))
        self._beside: list[tuple[Side, float, list[tuple[Point, Point, float]]]] = []
        for side, edge, way in ((Side.LEFT, box.left, -1), (Side.RIGHT, box.right, 1)):
            stubs = []
            for at in lanes.free(id, side, body.top, body.bottom):
                for out in (LONGEST_STUB - LANE_GAP, LONGEST_STUB):
                    x = edge + way * out
                    if lanes.level.at(at).is_clear(edge, x, self._ids):
                        stubs.append((Point(edge, at), Point(x, at), out))
            self._beside.append((side, edge, stubs))

    def to(self, y: float) -> list[_End]:
        """The shortest to the lane at ``y``."""
        body, middle = self._body, self._body.center.y
        ways: list[tuple[float, tuple[Point, ...]]] = []
        for side, edge, ports in self._over:
            room = edge - y if side is Side.TOP else y - edge
            if room >= STUB:
                ways += [(room + off, (Point(x, edge), Point(x, y))) for x, off in ports]
        for side, edge, stubs in self._beside:
            if body.top + PORT_GAP <= y <= body.bottom - PORT_GAP and self._lanes.is_free(
                self._id, side, y
            ):
                ways.append((OFF_CENTRE * abs(y - middle), (Point(edge, y),)))
            for start, turn, out in stubs:
                length = out + abs(y - turn.y) + OFF_CENTRE * abs(turn.y - middle)
                ways.append((length, (start, turn, Point(turn.x, y))))
        ways.sort(key=lambda way: way[0])
        ends: list[_End] = []
        for length, points in ways:
            if len(points) == 1 or self._lanes.upright.at(points[-1].x).is_clear(
                points[-2].y, y, self._ids
            ):
                ends.append(_End(self._lanes, length, points))
                if len(ends) == MAX_ENDS:
                    break
        return ends
