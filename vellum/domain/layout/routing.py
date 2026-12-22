"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import ceil

from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.grid import Grid, crosses, overlaps
from vellum.domain.layout.metrics import LABEL_PADDING, head_height, outline_inset
from vellum.domain.layout.problem import Axis, LabelWrapper, LayoutEdge, LayoutNode, TextBlock
from vellum.domain.layout.scene import PlacedLabel, Push, Route, Routes, RouteWarning

MAX_LABEL_WIDTH = 180.0
MIN_LABEL_WIDTH = 60.0
LABEL_GAP = 8.0
U_OFFSET = 20.0
ARROW_CLEARANCE = 16.0  # the 12 px arrowhead plus a 4 px visible stub
ROOM_STEP = 10.0  # by which a gap too small for a label is tried larger
LINE_CLEARANCE = 6.0  # where a boundary line ends the part a label is on
# Between two columns an arrow bends this far from the inner one, so that its long
# part, which holds the label, is on the outer side. Arrows that would share the
# bend's line are LANE_GAP apart, and one that can reach the inner box level runs straight.
BEND_OFFSET = 32.0
LANE_GAP = 14.0
MIN_STEP = 20.0  # a smaller one moves the outer end instead, when only it is there
PORT_GAP = 12.0  # between a level arrow and the others, or a corner, on the inner side


def _on_side(rect: Rect, side: Side, coord: float) -> Point:
    """The point on ``side`` of ``rect`` at ``coord`` along that side."""
    if side is Side.TOP:
        return Point(coord, rect.top)
    if side is Side.BOTTOM:
        return Point(coord, rect.bottom)
    if side is Side.LEFT:
        return Point(rect.left, coord)
    return Point(rect.right, coord)


def _opposite(side: Side) -> Side:
    return {
        Side.TOP: Side.BOTTOM,
        Side.BOTTOM: Side.TOP,
        Side.LEFT: Side.RIGHT,
        Side.RIGHT: Side.LEFT,
    }[side]


def _perpendicular(side: Side) -> str:
    """The axis of travel across ``side``'s perpendicular: "x" or "y"."""
    return "x" if side in (Side.TOP, Side.BOTTOM) else "y"


def _facing(rect: Rect, other: Rect, axis: str) -> Side:
    """The side of ``rect`` on ``axis`` ("x": left/right) that faces ``other``."""
    if axis == "x":
        return Side.RIGHT if other.center.x > rect.center.x else Side.LEFT
    return Side.BOTTOM if other.center.y > rect.center.y else Side.TOP


def _midpoint_coord(rect: Rect, side: Side) -> float:
    return rect.center.x if side in (Side.TOP, Side.BOTTOM) else rect.center.y


def _path(
    a: Rect,
    b: Rect,
    source_side: Side,
    target_side: Side,
    exit_coord: float | None = None,
    entry_coord: float | None = None,
) -> tuple[Point, ...]:
    """An orthogonal path from ``source_side`` of ``a`` to ``target_side`` of
    ``b``: an L for perpendicular sides, a Z through the midline for opposite
    sides, and a U offset outwards for the same side."""
    if exit_coord is None:
        exit_coord = _midpoint_coord(a, source_side)
    if entry_coord is None:
        entry_coord = _midpoint_coord(b, target_side)
    p = _on_side(a, source_side, exit_coord)
    q = _on_side(b, target_side, entry_coord)
    leaves_vertically = source_side in (Side.TOP, Side.BOTTOM)
    if leaves_vertically != (target_side in (Side.TOP, Side.BOTTOM)):
        corner = Point(p.x, q.y) if leaves_vertically else Point(q.x, p.y)
        return (p, corner, q)
    if source_side is target_side:
        if source_side is Side.LEFT:
            x = min(a.left, b.left) - U_OFFSET
            return (p, Point(x, p.y), Point(x, q.y), q)
        if source_side is Side.RIGHT:
            x = max(a.right, b.right) + U_OFFSET
            return (p, Point(x, p.y), Point(x, q.y), q)
        if source_side is Side.TOP:
            y = min(a.top, b.top) - U_OFFSET
            return (p, Point(p.x, y), Point(q.x, y), q)
        y = max(a.bottom, b.bottom) + U_OFFSET
        return (p, Point(p.x, y), Point(q.x, y), q)
    if leaves_vertically:
        if p.x == q.x:
            return (p, q)
        mid = (p.y + q.y) / 2
        return (p, Point(p.x, mid), Point(q.x, mid), q)
    if p.y == q.y:
        return (p, q)
    mid = (p.x + q.x) / 2
    return (p, Point(mid, p.y), Point(mid, q.y), q)


def _step(point: Point, side: Side, distance: float) -> Point:
    """``point`` moved ``distance`` outwards across ``side``."""
    if side is Side.TOP:
        return Point(point.x, point.y - distance)
    if side is Side.BOTTOM:
        return Point(point.x, point.y + distance)
    if side is Side.LEFT:
        return Point(point.x - distance, point.y)
    return Point(point.x + distance, point.y)


def _simplify(points: Sequence[Point]) -> tuple[Point, ...]:
    """Drop repeated points and points in the middle of a straight run."""
    out: list[Point] = []
    for point in points:
        if out and out[-1] == point:
            continue
        if len(out) >= 2:
            o, m = out[-2], out[-1]
            same_line = (o.x == m.x == point.x) or (o.y == m.y == point.y)
            onward = min(o.x, point.x) <= m.x <= max(o.x, point.x) and min(
                o.y, point.y
            ) <= m.y <= max(o.y, point.y)
            if same_line and onward:
                out[-1] = point
                continue
        out.append(point)
    return tuple(out)


def _detour(
    a: Rect,
    b: Rect,
    source_side: Side,
    target_side: Side,
    exit_coord: float | None,
    entry_coord: float | None,
    obstacles: Sequence[Rect],
) -> tuple[Point, ...]:
    """A path that leaves ``source_side`` of ``a``, goes around both boxes
    ``U_OFFSET`` clear of them and enters ``target_side`` of ``b`` from outside:
    the fewest crossings of the two boxes, then of ``obstacles``, then bends,
    then length."""
    if exit_coord is None:
        exit_coord = _midpoint_coord(a, source_side)
    if entry_coord is None:
        entry_coord = _midpoint_coord(b, target_side)
    p = _on_side(a, source_side, exit_coord)
    q = _on_side(b, target_side, entry_coord)
    s, t = _step(p, source_side, U_OFFSET), _step(q, target_side, U_OFFSET)
    xs = [min(a.left, b.left) - U_OFFSET, max(a.right, b.right) + U_OFFSET, s.x, t.x]
    ys = [min(a.top, b.top) - U_OFFSET, max(a.bottom, b.bottom) + U_OFFSET, s.y, t.y]
    for lo, hi, coords in (
        (min(a.right, b.right), max(a.left, b.left), xs),
        (min(a.bottom, b.bottom), max(a.top, b.top), ys),
    ):
        if lo < hi:
            coords.append((lo + hi) / 2)
    middles: list[tuple[Point, ...]] = [(), (Point(s.x, t.y),), (Point(t.x, s.y),)]
    middles += [(Point(x, s.y), Point(x, t.y)) for x in xs]
    middles += [(Point(s.x, y), Point(t.x, y)) for y in ys]
    best: tuple[tuple[int, int, int, float], tuple[Point, ...]] | None = None
    for middle in middles:
        points = _simplify((p, s, *middle, t, q))
        if any(m.x != n.x and m.y != n.y for m, n in zip(points, points[1:])):
            continue
        score = (
            sum(_path_crosses(points, [r]) for r in (a, b)),
            sum(_path_crosses(points, [r]) for r in obstacles),
            len(points) - 2,
            sum(abs(n.x - m.x) + abs(n.y - m.y) for m, n in zip(points, points[1:])),
        )
        if best is None or score < best[0]:
            best = (score, points)
    assert best is not None
    return best[1]


def _quoted(ids: Sequence[str]) -> str:
    """``ids`` as "'a'", "'a' and 'b'" or "'a', 'b' and 'c'"."""
    words = [f"'{id}'" for id in ids]
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _grown(rect: Rect, by: float) -> Rect:
    return Rect(rect.x - by, rect.y - by, rect.w + 2 * by, rect.h + 2 * by)


def _inside(rect: Rect, area: Rect) -> bool:
    return (
        area.left <= rect.left
        and rect.right <= area.right
        and area.top <= rect.top
        and rect.bottom <= area.bottom
    )


def _lone_lines(block: TextBlock) -> int:
    return sum(" " not in line.text for line in block.lines)


def _straddles(rect: Rect, area: Rect) -> bool:
    """Whether ``rect`` lies across ``area``'s outline: overlapping it, not inside it."""
    return overlaps(rect, area) and not _inside(rect, area)


def _length(p: Point, q: Point) -> float:
    return abs(q.x - p.x) + abs(q.y - p.y)


def _holds(area: Rect, piece: tuple[Point, Point]) -> bool:
    """Whether the middle of ``piece``, which crosses no boundary line, is in ``area``."""
    (p, q) = piece
    x, y = (p.x + q.x) / 2, (p.y + q.y) / 2
    return area.left < x < area.right and area.top < y < area.bottom


def _pieces(p: Point, q: Point, boundaries: Sequence[Rect]) -> list[tuple[Point, Point]]:
    """Segment ``p``-``q`` cut where it crosses a boundary line, in order from ``p``."""
    horizontal = p.y == q.y
    lo, hi = sorted((p.x, q.x) if horizontal else (p.y, q.y))
    fixed = p.y if horizontal else p.x
    cuts = set()
    for b in boundaries:
        span = (b.top, b.bottom) if horizontal else (b.left, b.right)
        if not span[0] < fixed < span[1]:
            continue
        for c in (b.left, b.right) if horizontal else (b.top, b.bottom):
            if lo < c < hi:
                cuts.add(c)
    start, stop = (p.x, q.x) if horizontal else (p.y, q.y)
    coords = [start, *sorted(cuts, reverse=start > stop), stop]
    point = (lambda c: Point(c, fixed)) if horizontal else (lambda c: Point(fixed, c))
    return [(point(a), point(b)) for a, b in zip(coords, coords[1:])]


def _path_crosses(points: Sequence[Point], obstacles: Sequence[Rect]) -> bool:
    return any(
        crosses(p, q, r) for p, q in zip(points, points[1:]) for r in obstacles
    )


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(
        self,
        placed: Mapping[str, Rect],
        edges: Sequence[LayoutEdge],
        boundaries: Sequence[Rect] = (),
        nodes: Sequence[LayoutNode] = (),
    ) -> Routes:
        """Route ``edges`` between the ``placed`` node rects (also the obstacles).
        Labels never straddle a ``boundaries`` outline. ``nodes`` tell the shape and
        the column of the placed ones; one that is missing is a box without a column."""
        shapes = {n.id: n.shape for n in nodes}
        columns = {n.id: n.column for n in nodes if n.column is not None}
        by_hand = {n.id for n in nodes if n.x or n.y}
        unplaced = {n.id for n in nodes} - by_hand
        bodies = {id: _body(rect, shapes.get(id, "box")) for id, rect in placed.items()}
        obstacles = Grid()
        taken = Grid()
        for id, rect in placed.items():
            obstacles.add(id, rect)
            taken.add(id, rect)
        plans = [self._plan(placed, bodies, columns, edge, obstacles) for edge in edges]
        ports = _spread_ports(bodies, edges, plans)
        steps = _column_steps(bodies, columns, edges, plans, ports)
        routes = []
        warnings: list[RouteWarning] = []
        pushes: list[Push] = []
        for i, (edge, (straight, source_side, target_side)) in enumerate(
            zip(edges, plans)
        ):
            a, b = placed[edge.source], placed[edge.target]
            body_a, body_b = bodies[edge.source], bodies[edge.target]
            step = steps.get(i)
            part = None
            if step is not None and not obstacles.crossed(step.points):
                points = step.points
            elif straight:
                if source_side in (Side.TOP, Side.BOTTOM):
                    lo, hi = max(a.left, b.left), min(a.right, b.right)
                else:
                    lo, hi = max(body_a.top, body_b.top), min(body_a.bottom, body_b.bottom)
                centre = _midpoint_coord(body_b, target_side)
                if lo < centre < hi and (i, "target") not in ports:
                    # Point at the target's centre when a straight line can and no
                    # other edge shares the target's side.
                    coord = centre
                else:
                    coord = ports.get((i, "source"), ports.get((i, "target"), (lo + hi) / 2))
                    coord = min(max(coord, lo), hi)
                points = (
                    _on_side(a, source_side, coord),
                    _on_side(b, target_side, coord),
                )
            else:
                exit_coord = ports.get((i, "source"), _midpoint_coord(body_a, source_side))
                entry_coord = ports.get((i, "target"), _midpoint_coord(body_b, target_side))
                points = _path(a, b, source_side, target_side, exit_coord, entry_coord)
                if _path_crosses(points, [a, b]):
                    others = [
                        r for k, r in placed.items() if k not in (edge.source, edge.target)
                    ]
                    points = _detour(
                        a, b, source_side, target_side, exit_coord, entry_coord, others
                    )
            crossed = obstacles.crossed(points)
            if step is not None and points == step.points:
                part = step.label_part
            if crossed:
                warnings.append(
                    RouteWarning(
                        f"arrow {edge.source} -> {edge.target} crosses {_quoted(crossed)}", i
                    )
                )
            label = None
            if edge.label:
                label = None
                if shapes.get(edge.source) == "person":
                    crossed_areas = [
                        area for area in boundaries if _inside(a, area) != _inside(b, area)
                    ]
                    if crossed_areas:
                        label = self._label_outside(edge, points, taken, boundaries, crossed_areas)
                        if label is None or self._is_cramped(edge, label, points, crossed_areas):
                            outer = max(crossed_areas, key=lambda area: area.w * area.h)
                            push = self._push(edge, i, a, b, outer, points)
                            if push is not None:
                                pushes.append(push)
                        if label is None and {edge.source, edge.target} & by_hand:
                            message = (
                                "no room outside the boundary for the label of"
                                f" {edge.source} -> {edge.target}"
                            )
                            warnings.append(RouteWarning(message, i))
                clear = True
                if label is None:
                    label, clear = self._place_label(edge, points, taken, boundaries, part)
                    if {edge.source, edge.target} <= unplaced and len(points) == 2:
                        alone = _lone_lines(label.text) > self._fewest_lone_lines(edge)
                        push = None if clear and not alone else self._push_apart(edge, i, a, b, boundaries, points)
                        if push is not None:
                            pushes.append(push)
                taken.add(edge.label, label.rect)
                if not clear:
                    arrow = f"{edge.source} -> {edge.target}"
                    covered = [k for k, r in placed.items() if overlaps(label.rect, r)]
                    message = (
                        f"label of {arrow} overlaps {_quoted(covered)}"
                        if covered
                        else f"no clear spot for the label of {arrow}"
                    )
                    warnings.append(RouteWarning(message, i))
            start = _drawn_end(a, shapes.get(edge.source, "box"), source_side, points[0])
            end = _drawn_end(b, shapes.get(edge.target, "box"), target_side, points[-1])
            points = (start, *points[1:-1], end)
            routes.append(Route(edge.source, edge.target, points, label))
        return Routes(tuple(routes), tuple(warnings), tuple(pushes))

    def _push(
        self,
        edge: LayoutEdge,
        index: int,
        a: Rect,
        b: Rect,
        area: Rect,
        points: Sequence[Point],
    ) -> Push | None:
        """The room that the label lacks between ``area`` and the end outside it,
        on the axis along which the arrow meets that end; None if it lacks none."""
        source_outside = not _inside(a, area)
        box = a if source_outside else b
        near, far = points[:2] if source_outside else points[:-3:-1]
        # The arrowhead is at the target.
        clearance = LINE_CLEARANCE if source_outside else ARROW_CLEARANCE
        ends = 2 * (LABEL_PADDING + clearance)
        x_axis = near.y == far.y
        (lo, hi), (start, stop) = (
            ((box.left, box.right), (area.left, area.right))
            if x_axis
            else ((box.top, box.bottom), (area.top, area.bottom))
        )
        if hi <= start:
            space, at = start - hi, start
        elif stop <= lo:
            space, at = lo - stop, stop
        else:
            return None
        needed = self._room_along(edge, ends, space) if x_axis else self._room_across(edge, ends)
        if needed <= space:
            return None
        return Push(Axis.X if x_axis else Axis.Y, at, ceil(needed - space), index)

    def _push_apart(
        self,
        edge: LayoutEdge,
        index: int,
        a: Rect,
        b: Rect,
        boundaries: Sequence[Rect],
        points: Sequence[Point],
    ) -> Push | None:
        """The room that the label lacks on a straight arrow between two boxes, in
        the part outside every boundary that it crosses."""
        crossed = [area for area in boundaries if _inside(a, area) != _inside(b, area)]
        parts = [
            part
            for part in _pieces(points[0], points[1], crossed)
            if not any(_holds(area, part) for area in crossed)
        ]
        if not parts:
            return None
        p, q = max(parts, key=lambda s: _length(*s))
        ends = 2 * (LABEL_PADDING + ARROW_CLEARANCE)
        space = _length(p, q)
        if p.y == q.y:
            axis, at, needed = Axis.X, max(p.x, q.x), self._room_along(edge, ends, space)
        else:
            axis, at, needed = Axis.Y, max(p.y, q.y), self._room_across(edge, ends)
        return Push(axis, at, ceil(needed - space), index) if needed > space else None

    def _is_cramped(
        self,
        edge: LayoutEdge,
        label: PlacedLabel,
        points: Sequence[Point],
        crossed: Sequence[Rect],
    ) -> bool:
        """Whether the label leaves a word alone that need not be, or hides the
        whole part of the arrow that it is on."""
        if _lone_lines(label.text) > self._fewest_lone_lines(edge):
            return True
        r = label.rect
        for p, q in zip(points, points[1:]):
            if p.x == q.x and r.left < p.x < r.right:
                for a, b in _pieces(p, q, crossed):
                    lo, hi = sorted((a.y, b.y))
                    if lo <= r.center.y <= hi:
                        return hi - lo < r.h + 2 * (LABEL_PADDING + LINE_CLEARANCE)
        return False

    def _fewest_lone_lines(self, edge: LayoutEdge) -> int:
        return _lone_lines(self._wrap_label(edge.label, MAX_LABEL_WIDTH))

    def _room_along(self, edge: LayoutEdge, ends: float, space: float) -> float:
        """The shortest horizontal part, ``space`` or longer, that holds the label
        with no more words alone on a line than at its full width."""
        most = self._fewest_lone_lines(edge)
        shortest = MIN_LABEL_WIDTH + 2 * (LABEL_PADDING + ARROW_CLEARANCE)
        room = max(space, shortest)
        while room - ends < MAX_LABEL_WIDTH:
            block = self._wrap_label(edge.label, room - ends)
            if block.size.w <= room - ends and _lone_lines(block) <= most:
                return room
            room += ROOM_STEP
        return max(space, MAX_LABEL_WIDTH + ends)

    def _room_across(self, edge: LayoutEdge, ends: float) -> float:
        return self._wrap_label(edge.label, MAX_LABEL_WIDTH).size.h + ends

    def _label_outside(
        self,
        edge: LayoutEdge,
        points: Sequence[Point],
        taken: Grid,
        boundaries: Sequence[Rect],
        crossed: Sequence[Rect],
    ) -> PlacedLabel | None:
        """The label on the longest part of the path that is outside every
        boundary in ``crossed`` and has a clear slot, if any."""
        parts = [
            piece
            for p, q in zip(points, points[1:])
            for piece in _pieces(p, q, boundaries)
            if not any(_holds(area, piece) for area in crossed)
        ]
        for p, q in sorted(parts, key=lambda s: -_length(*s)):
            cut = q not in points and (p not in points or p == points[0])
            label = self._clear_slot(edge, p, q, cut, taken, boundaries)
            if label is not None and not any(overlaps(label.rect, area) for area in crossed):
                return label
        return None

    def _clear_slot(
        self,
        edge: LayoutEdge,
        p: Point,
        q: Point,
        cut: bool,
        taken: Grid,
        boundaries: Sequence[Rect],
    ) -> PlacedLabel | None:
        block, candidates = self._label_slots(edge, p, q, cut)
        for rect in candidates:
            background = _grown(rect, LABEL_PADDING)
            if not taken.hits(rect) and not any(
                _straddles(background, area) for area in boundaries
            ):
                return PlacedLabel(rect, block)
        return None

    def _place_label(
        self,
        edge: LayoutEdge,
        points: Sequence[Point],
        taken: Grid,
        boundaries: Sequence[Rect],
        part: tuple[Point, Point] | None,
    ) -> tuple[PlacedLabel, bool]:
        """The label, on ``part`` or else on the longest segment, and whether it found a slot clear of what is ``taken``
        (nodes and labels placed before it) that straddles no boundary line."""
        p, q = part or max(
            zip(points, points[1:]), key=lambda s: _length(*s)
        )
        # Boundary lines cut the segment into pieces; try them from the source
        # side on, so an arrow from a person keeps its label outside the system.
        pieces = _pieces(p, q, boundaries)
        for a, b in pieces:
            cut = b != q and (a != p or p == points[0])
            label = self._clear_slot(edge, a, b, cut, taken, boundaries)
            if label is not None:
                return label, True
        # No piece has a clear slot: centre on the whole segment.
        block, candidates = self._label_slots(edge, p, q)
        return PlacedLabel(candidates[0], block), False

    def _label_slots(
        self, edge: LayoutEdge, p: Point, q: Point, cut: bool = False
    ) -> tuple[TextBlock, tuple[Rect, ...]]:
        """The wrapped label for segment ``p``-``q`` and its slots, best first.
        A ``cut`` segment ends at a boundary line and holds no arrowhead or bend."""
        length = _length(p, q)
        # A label lies across a vertical segment, so only a horizontal one
        # bounds its width. Round away float noise (358.9 - 158.9 != 200).
        horizontal = p.y == q.y
        # The background must leave the arrowhead and a stub visible at both ends.
        room = length - 2 * (LABEL_PADDING + ARROW_CLEARANCE)
        gained = 2 * (ARROW_CLEARANCE - LINE_CLEARANCE) if cut else 0.0
        width = min(MAX_LABEL_WIDTH, room + gained) if horizontal else MAX_LABEL_WIDTH
        if horizontal and room < MIN_LABEL_WIDTH:
            # Too short to hold the label: wrap it normally and let it sit beside.
            width = MAX_LABEL_WIDTH
        block = self._wrap_label(edge.label, round(width, 6))
        w, h = block.size.w, block.size.h
        mid = Point((p.x + q.x) / 2, (p.y + q.y) / 2)
        return block, (
            Rect(mid.x - w / 2, mid.y - h / 2, w, h),
            Rect(mid.x - w - LABEL_GAP, mid.y - h / 2, w, h),
            Rect(mid.x + LABEL_GAP, mid.y - h / 2, w, h),
            Rect(mid.x - w / 2, mid.y - h - LABEL_GAP, w, h),
            Rect(mid.x - w / 2, mid.y + LABEL_GAP, w, h),
        )

    def _plan(
        self,
        placed: Mapping[str, Rect],
        bodies: Mapping[str, Rect],
        columns: Mapping[str, int],
        edge: LayoutEdge,
        obstacles: Grid,
    ) -> _Plan:
        """Decide whether ``edge`` is straight, and the sides it attaches to."""
        a, b = placed[edge.source], placed[edge.target]
        body_a, body_b = bodies[edge.source], bodies[edge.target]

        def clear(source_side: Side, target_side: Side) -> bool:
            ends = _midpoint_coord(body_a, source_side), _midpoint_coord(body_b, target_side)
            return not obstacles.crossed(_path(a, b, source_side, target_side, *ends))

        if edge.from_side or edge.to_side:
            from_side = edge.from_side or _facing(a, b, _perpendicular(edge.to_side))
            to_side = edge.to_side or _facing(b, a, _perpendicular(from_side))
            return (False, from_side, to_side)
        beside = a.right < b.left or b.right < a.left
        if beside and abs(columns.get(edge.source, 0) - columns.get(edge.target, 0)) == 1:
            sides = _facing(a, b, "x"), _facing(b, a, "x")
            if clear(*sides):
                return (False, *sides)
        if max(a.left, b.left) < min(a.right, b.right):
            down = b.center.y > a.center.y
            return (True, *((Side.BOTTOM, Side.TOP) if down else (Side.TOP, Side.BOTTOM)))
        if max(body_a.top, body_b.top) < min(body_a.bottom, body_b.bottom):
            right = b.center.x > a.center.x
            return (True, *((Side.RIGHT, Side.LEFT) if right else (Side.LEFT, Side.RIGHT)))
        horizontal = _facing(a, b, "x")
        vertical = _facing(body_a, body_b, "y")
        # L routes first (one bend), then Z routes through the midline (two).
        candidates = (
            (horizontal, _opposite(vertical)),
            (vertical, _opposite(horizontal)),
            (horizontal, _opposite(horizontal)),
            (vertical, _opposite(vertical)),
        )
        for sides in candidates:
            if clear(*sides):
                return (False, *sides)
        return (False, *candidates[0])


def _body(rect: Rect, shape: str) -> Rect:
    """The part of ``rect`` whose left and right sides an arrow can meet."""
    head = head_height(shape, rect.w)
    return Rect(rect.x, rect.y + head, rect.w, rect.h - head)


def _drawn_end(rect: Rect, shape: str, side: Side, point: Point) -> Point:
    """``point`` on ``side`` of ``rect`` moved in to the outline of ``shape``."""
    coord = point.x if side in (Side.TOP, Side.BOTTOM) else point.y
    inset = outline_inset(shape, rect, side, coord)
    return _step(point, side, -inset) if inset else point


# (straight, source side, target side)
_Plan = tuple[bool, Side, Side]


@dataclass(frozen=True)
class _Step:
    """A path between two columns and the part of it that is free for the label."""

    points: tuple[Point, ...]
    label_part: tuple[Point, Point]


@dataclass(frozen=True)
class _Member:
    """An arrow at a side of the inner box, by its edge: whether it runs inward, its
    ends, and the body of the outer box when no other arrow uses that side of it."""

    edge: int
    inward: bool
    outer: Point
    inner: Point
    free: Rect | None


def _column_steps(
    bodies: Mapping[str, Rect],
    columns: Mapping[str, int],
    edges: Sequence[LayoutEdge],
    plans: Sequence[_Plan],
    ports: Mapping[tuple[int, str], float],
) -> dict[int, _Step]:
    """The paths, by edge, of those that run sideways between neighbouring columns:
    from the middle of the outer box to a bend near the inner one, the one in
    column 1, or straight across when the two are about level."""
    sides: dict[tuple[str, Side], list[_Member]] = {}
    for i, (edge, (straight, source_side, target_side)) in enumerate(zip(edges, plans)):
        column, other = columns.get(edge.source), columns.get(edge.target)
        if column is None or other is None or abs(column - other) != 1:
            continue
        sideways = source_side in (Side.LEFT, Side.RIGHT) and target_side is _opposite(source_side)
        if straight or edge.from_side or edge.to_side or not sideways:
            continue
        a, b = bodies[edge.source], bodies[edge.target]
        p = _on_side(a, source_side, ports.get((i, "source"), a.center.y))
        q = _on_side(b, target_side, ports.get((i, "target"), b.center.y))
        if other == 1:
            free = a if (i, "source") not in ports else None
            sides.setdefault((edge.target, target_side), []).append(_Member(i, True, p, q, free))
        else:
            free = b if (i, "target") not in ports else None
            sides.setdefault((edge.source, source_side), []).append(_Member(i, False, q, p, free))
    steps: dict[int, _Step] = {}
    for (id, side), members in sides.items():
        steps.update(_side_steps(bodies[id], side, members))
    return steps


def _side_steps(inner_body: Rect, side: Side, members: Sequence[_Member]) -> dict[int, _Step]:
    """The steps that share ``side`` of the inner box."""
    outer_ys = {m.edge: m.outer.y for m in members}
    inner_ys = {m.edge: m.inner.y for m in members}
    for m in members:
        i, y = m.edge, m.outer.y
        lo, hi = sorted((y, inner_ys[i]))
        others = [other for k, other in inner_ys.items() if k != i]
        inside = inner_body.top + PORT_GAP <= y <= inner_body.bottom - PORT_GAP
        if inside and not any(lo - PORT_GAP < other < hi + PORT_GAP for other in others):
            inner_ys[i] = y
        elif hi - lo < MIN_STEP and m.free and m.free.top < inner_ys[i] < m.free.bottom:
            outer_ys[i] = inner_ys[i]
    bends: dict[int, float] = {}
    gap = min(abs(m.outer.x - m.inner.x) for m in members)
    first = min(BEND_OFFSET, gap / 2)
    for above in (True, False):
        lanes = sorted(
            (-abs(outer_ys[i] - inner_ys[i]), i)
            for i in outer_ys
            if outer_ys[i] != inner_ys[i] and (outer_ys[i] < inner_ys[i]) is above
        )
        lane = min(LANE_GAP, (gap / 2 - first) / max(len(lanes) - 1, 1))
        bends.update((i, first + n * lane) for n, (_, i) in enumerate(lanes))
    steps: dict[int, _Step] = {}
    for m in members:
        start = Point(m.outer.x, outer_ys[m.edge])
        end = Point(m.inner.x, inner_ys[m.edge])
        points = (start, end)
        if m.edge in bends:
            x = _step(end, side, bends[m.edge]).x
            points = (start, Point(x, start.y), Point(x, end.y), end)
        part = (start, Point(_step(end, side, max(bends.values(), default=0.0)).x, start.y))
        steps[m.edge] = _Step(points if m.inward else points[::-1], part if m.inward else part[::-1])
    return steps


def _spread_ports(
    placed: Mapping[str, Rect], edges: Sequence[LayoutEdge], plans: Sequence[_Plan]
) -> dict[tuple[int, str], float]:
    """Spread the route ends that share a node side evenly over its middle two
    thirds (1/6 to 5/6), ordered by the position of the other end. Returns coords by (edge, end)."""
    groups: dict[tuple[str, Side], list[tuple[float, int, str]]] = {}
    for i, (edge, (_, source_side, target_side)) in enumerate(zip(edges, plans)):
        ends = (
            (edge.source, source_side, edge.target, "source"),
            (edge.target, target_side, edge.source, "target"),
        )
        for node, side, other, end in ends:
            key = _midpoint_coord(placed[other], side)
            groups.setdefault((node, side), []).append((key, i, end))
    ports: dict[tuple[int, str], float] = {}
    for (node, side), members in groups.items():
        if len(members) < 2:
            continue
        rect = placed[node]
        start, length = (
            (rect.left, rect.w) if side in (Side.TOP, Side.BOTTOM) else (rect.top, rect.h)
        )
        # Evenly over the side's middle two thirds: 1/6 .. 5/6, symmetric about its centre.
        gaps = len(members) - 1
        for n, (_, i, end) in enumerate(sorted(members, key=lambda m: (m[0], m[1]))):
            # 1/6 + n * (2/3) / gaps, kept as one division to avoid float noise
            ports[(i, end)] = start + length * (gaps + 4 * n) / (6 * gaps)
    return ports
