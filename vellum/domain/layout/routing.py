"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.grid import Grid, crosses, overlaps
from vellum.domain.layout.metrics import LABEL_PADDING, head_height, outline_inset
from vellum.domain.layout.problem import LabelWrapper, LayoutEdge, LayoutNode, TextBlock
from vellum.domain.layout.scene import PlacedLabel, Route, Routes, RouteWarning

MAX_LABEL_WIDTH = 180.0
MIN_LABEL_WIDTH = 60.0
LABEL_GAP = 8.0
U_OFFSET = 20.0
ARROW_CLEARANCE = 16.0  # the 12 px arrowhead plus a 4 px visible stub
# Between two columns an arrow bends this far from the inner one, so that its long
# part, which holds the label, is on the outer side. Arrows that would share the
# bend's line are LANE_GAP apart, and a step under MIN_STEP is left out.
BEND_OFFSET = 32.0
LANE_GAP = 14.0
MIN_STEP = 20.0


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


def _straddles(rect: Rect, area: Rect) -> bool:
    """Whether ``rect`` lies across ``area``'s outline: overlapping it, not inside it."""
    inside = (
        area.left <= rect.left
        and rect.right <= area.right
        and area.top <= rect.top
        and rect.bottom <= area.bottom
    )
    return overlaps(rect, area) and not inside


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
        for i, (edge, (straight, source_side, target_side)) in enumerate(
            zip(edges, plans)
        ):
            a, b = placed[edge.source], placed[edge.target]
            body_a, body_b = bodies[edge.source], bodies[edge.target]
            step = steps.get(i)
            if step is not None and not obstacles.crossed(step):
                points = step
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
            if crossed:
                warnings.append(
                    RouteWarning(
                        f"arrow {edge.source} -> {edge.target} crosses {_quoted(crossed)}", i
                    )
                )
            label = None
            if edge.label:
                label, clear = self._place_label(edge, points, taken, boundaries)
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
        return Routes(routes=tuple(routes), warnings=tuple(warnings))

    def _place_label(
        self,
        edge: LayoutEdge,
        points: Sequence[Point],
        taken: Grid,
        boundaries: Sequence[Rect] = (),
    ) -> tuple[PlacedLabel, bool]:
        """The label and whether it found a slot clear of what is ``taken``
        (nodes and labels placed before it) that straddles no boundary line."""
        _, p, q = max(
            ((abs(q.x - p.x) + abs(q.y - p.y), p, q) for p, q in zip(points, points[1:])),
            key=lambda s: s[0],
        )
        # Boundary lines cut the segment into pieces; try them from the source
        # side on, so an arrow from a person keeps its label outside the system.
        pieces = _pieces(p, q, boundaries)
        for a, b in pieces:
            block, candidates = self._label_slots(edge, a, b)
            for rect in candidates:
                if not taken.hits(rect) and not any(
                    _straddles(rect, area) for area in boundaries
                ):
                    return PlacedLabel(rect, block), True
        if len(pieces) > 1:
            # No piece has a clear slot: centre on the whole segment.
            block, candidates = self._label_slots(edge, p, q)
        return PlacedLabel(candidates[0], block), False

    def _label_slots(
        self, edge: LayoutEdge, p: Point, q: Point
    ) -> tuple[TextBlock, tuple[Rect, ...]]:
        """The wrapped label for segment ``p``-``q`` and its slots, best first."""
        length = abs(q.x - p.x) + abs(q.y - p.y)
        # A label lies across a vertical segment, so only a horizontal one
        # bounds its width. Round away float noise (358.9 - 158.9 != 200).
        horizontal = p.y == q.y
        # The background must leave the arrowhead and a stub visible at both ends.
        clearance = 2 * (LABEL_PADDING + ARROW_CLEARANCE)
        width = min(MAX_LABEL_WIDTH, length - clearance) if horizontal else MAX_LABEL_WIDTH
        if width < MIN_LABEL_WIDTH:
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


def _column_steps(
    bodies: Mapping[str, Rect],
    columns: Mapping[str, int],
    edges: Sequence[LayoutEdge],
    plans: Sequence[_Plan],
    ports: Mapping[tuple[int, str], float],
) -> dict[int, tuple[Point, ...]]:
    """The paths, by edge, of those that run sideways between neighbouring columns:
    from the middle of the outer box to a bend near the inner one, the one in
    column 1, or straight across when the step would be too small to see."""
    bends: dict[tuple[str, Side, bool], list[tuple[float, int]]] = {}
    ends: dict[int, tuple[Point, Point, bool]] = {}
    steps: dict[int, tuple[Point, ...]] = {}
    for i, (edge, (straight, source_side, target_side)) in enumerate(zip(edges, plans)):
        if straight or edge.from_side or edge.to_side or source_side is not _opposite(target_side):
            continue
        if source_side in (Side.TOP, Side.BOTTOM):
            continue
        column, other = columns.get(edge.source), columns.get(edge.target)
        if column is None or other is None or abs(column - other) != 1:
            continue
        a, b = bodies[edge.source], bodies[edge.target]
        p = _on_side(a, source_side, ports.get((i, "source"), a.center.y))
        q = _on_side(b, target_side, ports.get((i, "target"), b.center.y))
        inward = other == 1
        outer, inner = (p, q) if inward else (q, p)
        body = b if inward else a
        if abs(p.y - q.y) < MIN_STEP and body.top < outer.y < body.bottom:
            steps[i] = (Point(p.x, outer.y), Point(q.x, outer.y))
            continue
        ends[i] = (p, q, inward)
        side = target_side if inward else source_side
        inner_id = edge.target if inward else edge.source
        bends.setdefault((inner_id, side, outer.y < inner.y), []).append(
            (abs(p.y - q.y), i)
        )
    for (_, side, _), members in bends.items():
        gap = min(abs(ends[i][0].x - ends[i][1].x) for _, i in members)
        first = min(BEND_OFFSET, gap / 2)
        lane = min(LANE_GAP, (gap / 2 - first) / max(len(members) - 1, 1))
        for n, (_, i) in enumerate(sorted(members, key=lambda m: (-m[0], m[1]))):
            p, q, inward = ends[i]
            x = _step(q if inward else p, side, first + n * lane).x
            steps[i] = (p, Point(x, p.y), Point(x, q.y), q)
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
