from __future__ import annotations

from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import chain
from math import ceil

from vellum.domain.layout.errors import named
from vellum.domain.layout.geometry import Point, Rect, Side
from vellum.domain.layout.detour import CLEARANCE, Detours
from vellum.domain.layout.grid import Grid, overlaps
from vellum.domain.layout.jumps import find_jumps, jump_rect
from vellum.domain.layout.metrics import ARROWHEAD, LABEL_PADDING, head_height, outline_inset
from vellum.domain.layout.paths import (
    BORDER_CLEARANCE,
    LANE_GAP,
    PORT_GAP,
    along,
    grown,
    path_crosses,
    segment,
    simplify,
)
from vellum.domain.layout.problem import (
    Axis,
    DirectionalConstraint,
    LabelWrapper,
    LayoutEdge,
    LayoutNode,
    TextBlock,
    growing_gap,
)
from vellum.domain.layout.scene import PlacedLabel, Push, Route, Routes, RouteWarning

MAX_LABEL_WIDTH = 180.0
MIN_LABEL_WIDTH = 60.0
LABEL_GAP = 8.0
U_OFFSET = 20.0
ARROW_CLEARANCE = ARROWHEAD + 4.0  # a visible stub
SLIDE_STEP = 10.0  # by which a label moves along its line, off another arrow
MAX_SLIDES = 12  # each way
MAX_KEPT_OFF = 200  # with more arrows hardly a spot is off all of them, and looking takes too long
ROOM_STEP = 10.0  # by which a gap too small for a label is tried larger
MAX_AROUND = 50  # arrows that look for a way around the boxes, which takes a while for each
MAX_ROUNDS = 3
MAX_BETWEEN = 8  # with more boxes crossed, looking between them takes too long
OUTLINE = 1.0  # half the width of a line, which a label's background may not cover
LINE_CLEARANCE = 6.0  # where a boundary line ends the part a label is on
LINE_ROOM = 24.0  # the same where no gap is written, so the boxes may move further
TIGHT_LINE_ROOM = 16.0  # the least there, if it keeps them from moving
# Between two columns an arrow bends this far from the inner one, so that its long
# part, which holds the label, is on the outer side. Arrows that would share the
# bend's line are LANE_GAP apart, and one that can reach the inner box level runs straight.
BEND_OFFSET = 32.0
MAX_LANES = 4  # each way, tried for the bends of an arrow
NEAR_LINE = 6.0  # closer than this, two lines look like one
SHARED_LINE = 10  # arrows crossed that are as bad as one to run along
MIN_STEP = 20.0  # a smaller one moves the outer end instead, when only it is there


def _on_side(rect: Rect, side: Side, coord: float) -> Point:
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
    return "x" if side in (Side.TOP, Side.BOTTOM) else "y"


def _facing(rect: Rect, other: Rect, axis: str) -> Side:
    """``axis`` "x" is the left or right side, "y" the top or bottom."""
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
    """An L for perpendicular sides, a Z for opposite ones and a U for the same side."""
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
    if side is Side.TOP:
        return Point(point.x, point.y - distance)
    if side is Side.BOTTOM:
        return Point(point.x, point.y + distance)
    if side is Side.LEFT:
        return Point(point.x - distance, point.y)
    return Point(point.x + distance, point.y)


def _detour(
    a: Rect,
    b: Rect,
    source_side: Side,
    target_side: Side,
    exit_coord: float | None,
    entry_coord: float | None,
    obstacles: Sequence[Rect],
) -> tuple[Point, ...]:
    """Goes around both boxes: the fewest crossings of them, then of ``obstacles``, then
    bends, then length."""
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
        points = simplify((p, s, *middle, t, q))
        if any(m.x != n.x and m.y != n.y for m, n in zip(points, points[1:])):
            continue
        score = (
            sum(path_crosses(points, [r]) for r in (a, b)),
            sum(path_crosses(points, [r]) for r in obstacles),
            len(points) - 2,
            sum(abs(n.x - m.x) + abs(n.y - m.y) for m, n in zip(points, points[1:])),
        )
        if best is None or score < best[0]:
            best = (score, points)
    assert best is not None
    return best[1]


def _quoted(ids: Sequence[str]) -> str:
    words = [f"'{id}'" for id in ids]
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} and {words[-1]}"


def _inside(rect: Rect, area: Rect) -> bool:
    return (
        area.left <= rect.left
        and rect.right <= area.right
        and area.top <= rect.top
        and rect.bottom <= area.bottom
    )


def _outermost(rect: Rect, areas: Sequence[Rect]) -> Rect | None:
    around = [area for area in areas if _inside(rect, area)]
    return max(around, key=lambda area: area.w * area.h, default=None)


def _lone_lines(block: TextBlock) -> int:
    return sum(" " not in line.text for line in block.lines)


def _straddles(rect: Rect, area: Rect) -> bool:
    return overlaps(rect, area) and not _inside(rect, area)


def _covers(label: Rect, name: Rect) -> bool:
    return overlaps(grown(label, LABEL_PADDING), name)


def _length(p: Point, q: Point) -> float:
    return abs(q.x - p.x) + abs(q.y - p.y)


def _is_on(rect: Rect, p: Point, q: Point) -> bool:
    return rect.top < p.y < rect.bottom if p.y == q.y else rect.left < p.x < rect.right


def _holds(area: Rect, piece: tuple[Point, Point]) -> bool:
    """``piece`` crosses no boundary line, so its middle decides."""
    (p, q) = piece
    x, y = (p.x + q.x) / 2, (p.y + q.y) / 2
    return area.left < x < area.right and area.top < y < area.bottom


def _pieces(p: Point, q: Point, boundaries: Sequence[Rect]) -> list[tuple[Point, Point]]:
    """Cut at the boundary lines, in order from ``p``."""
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


def _is_direct(edge: LayoutEdge, nodes: Mapping[str, LayoutNode]) -> bool:
    """One end is placed beside, above or below the other."""
    return any(
        isinstance(constraint, DirectionalConstraint) and constraint.target == other
        for id, other in ((edge.source, edge.target), (edge.target, edge.source))
        if id in nodes
        for constraint in (nodes[id].x, nodes[id].y)
    )


def _between(length: float) -> float:
    """The width of a label that stands clear of the boxes at both ends of a level segment."""
    return length - 2 * (LABEL_PADDING + OUTLINE)


def _may_narrow(p: Point, q: Point) -> bool:
    return p.y == q.y and MIN_LABEL_WIDTH <= _between(_length(p, q)) < MAX_LABEL_WIDTH


def _words(text: TextBlock) -> list[str]:
    return [word for line in text.lines for word in line.text.split()]


def _is_squeezed(
    label: PlacedLabel, points: Sequence[Point], crossed: Sequence[Rect], clearance: float
) -> bool:
    """The part of the arrow it is on or beside is too short to show at both ends of it."""
    r = label.rect
    near = grown(r, LABEL_GAP + 1)
    for p, q in zip(points, points[1:]):
        if not _is_on(near, p, q):
            continue
        horizontal = p.y == q.y
        middle, size = (r.center.x, r.w) if horizontal else (r.center.y, r.h)
        for a, b in _pieces(p, q, crossed):
            lo, hi = sorted((a.x, b.x) if horizontal else (a.y, b.y))
            if lo <= middle <= hi:
                return hi - lo < size + 2 * (LABEL_PADDING + clearance)
    return False


def _moved(points: Sequence[Point], part: int, to: float) -> tuple[Point, ...]:
    level = points[part].y == points[part + 1].y
    return tuple(
        (Point(p.x, to) if level else Point(to, p.y)) if i in (part, part + 1) else p
        for i, p in enumerate(points)
    )


def _off_borders(
    points: tuple[Point, ...],
    ends: tuple[Rect, Rect],
    bodies: tuple[Rect, Rect],
    boundaries: Sequence[Rect],
    others: Sequence[Rect],
    taken: tuple[Collection[float], Collection[float]],
) -> tuple[Point, ...]:
    """Each part beside a line of ``boundaries`` moves off it by the least that keeps the ends on their
    boxes, clear of the ports ``taken`` there, and crosses no more boxes. One that cannot stays."""
    crossed = sum(path_crosses(points, [r]) for r in others)

    def fits(moved: tuple[Point, ...]) -> bool:
        for box, used, end, before, onward, after in (
            (bodies[0], taken[0], moved[0], points[0], moved[1], points[1]),
            (bodies[1], taken[1], moved[-1], points[-1], moved[-2], points[-2]),
        ):
            level = end.y == onward.y
            if end != before:
                at, lo, hi = (end.y, box.top, box.bottom) if level else (end.x, box.left, box.right)
                if not lo + PORT_GAP <= at <= hi - PORT_GAP:
                    return False
                if any(abs(at - port) < PORT_GAP for port in used):
                    return False
            # It still leaves the box on the same side, with a stub to see.
            out = onward.x - end.x if level else onward.y - end.y
            was = after.x - before.x if level else after.y - before.y
            if out * was <= 0 or abs(out) < min(abs(was), ARROW_CLEARANCE):
                return False
        return (
            not path_crosses(moved, ends)
            and sum(path_crosses(moved, [r]) for r in others) <= crossed
        )

    while beside := along(points, boundaries):
        better = None
        for part in beside:
            level = points[part].y == points[part + 1].y
            at = points[part].y if level else points[part].x
            lines = [
                line for r in boundaries for line in ((r.top, r.bottom) if level else (r.left, r.right))
            ]
            for to in sorted(
                (line + by for line in lines for by in (-BORDER_CLEARANCE, BORDER_CLEARANCE)),
                key=lambda to: abs(to - at),
            ):
                moved = _moved(points, part, to)
                if len(along(moved, boundaries)) < len(beside) and fits(moved):
                    better = moved
                    break
            if better is not None:
                break
        if better is None:
            break
        points = better
    return points


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(
        self,
        placed: Mapping[str, Rect],
        edges: Sequence[LayoutEdge],
        boundaries: Sequence[Rect] = (),
        nodes: Sequence[LayoutNode] = (),
        names: Mapping[str, Rect] = {},
    ) -> Routes:
        """The ``placed`` rects are also the obstacles. An id missing from ``nodes`` is a box
        without a column. ``names`` is where each boundary's name is drawn."""
        shapes = {n.id: n.shape for n in nodes}
        columns = {n.id: n.column for n in nodes if n.column is not None}
        by_hand = {n.id for n in nodes if n.x or n.y}
        unplaced = {n.id for n in nodes} - by_hand
        by_id = {n.id: n for n in nodes}
        bodies = {id: _body(rect, shapes.get(id, "box")) for id, rect in placed.items()}
        obstacles = Grid()
        taken = Grid()
        for id, rect in placed.items():
            obstacles.add(id, rect)
            taken.add(id, rect)
        plans = [
            self._plan(placed, bodies, columns, edge, obstacles, boundaries) for edge in edges
        ]
        drawn = _Drawing(placed, bodies, columns, edges, obstacles, boundaries)
        paths, steps = drawn.paths(plans, ())
        self._go_around(drawn, plans, paths, steps, names)
        lines = Grid()
        for i, points in enumerate(paths if len(paths) <= MAX_KEPT_OFF else ()):
            for p, q in zip(points, points[1:]):
                lines.add(str(i), segment(p, q))
        jumps = find_jumps(paths)
        hops = Grid()
        for i, found in enumerate(jumps):
            for jump in found:
                hops.add(str(i), jump_rect(jump))
        routes = []
        warnings: list[RouteWarning] = []
        pushes: list[Push] = []
        for i, (edge, points, (_, source_side, target_side)) in enumerate(zip(edges, paths, plans)):
            a, b = placed[edge.source], placed[edge.target]
            step = steps.get(i)
            part = step.label_part if step is not None and points == step.points else None

            def covers_arrow(label: Rect, own: str = str(i)) -> bool:
                return lines.hits_other(label, own, LABEL_PADDING)

            def covers_jump(label: Rect, covers_arrow: _CoversArrow = covers_arrow) -> bool:
                return hops.hits(label, LABEL_PADDING) or covers_arrow(label)

            avoid = (covers_jump, covers_arrow) if any(jumps) else (covers_arrow,)
            crossed = obstacles.crossed(points)
            if crossed:
                warnings.append(
                    RouteWarning(
                        f"arrow {edge.source} -> {edge.target} crosses {_quoted(crossed)}", i
                    )
                )
            label = None
            if edge.label:
                crossed_areas = [
                    area for area in boundaries if _inside(a, area) != _inside(b, area)
                ]
                between = [placed[id] for id in crossed] if len(crossed) <= MAX_BETWEEN else []
                ends = {edge.source, edge.target}
                from_person = shapes.get(edge.source) == "person"
                unwritten = ends <= unplaced or growing_gap(edge, by_id) is not None
                clearance = LINE_ROOM if unwritten else LINE_CLEARANCE
                clear, pushed = True, False
                if crossed_areas and not from_person:
                    usual, clear = self._place_label(
                        edge, points, taken, boundaries, part, between, names, clearance, avoid
                    )
                    inside = any(overlaps(usual.rect, area) for area in crossed_areas)
                    squeezed = _is_squeezed(usual, points, crossed_areas, clearance)
                    if clear and not inside and not squeezed and not covers_arrow(usual.rect):
                        label = usual
                if crossed_areas and label is None:

                    def outside(clearance: float) -> tuple[PlacedLabel | None, bool]:
                        """And whether it has the room it needs."""
                        label = self._label_outside(
                            edge, points, taken, boundaries, crossed_areas, names, clearance, avoid
                        )
                        return label, (
                            label is not None
                            and not _is_squeezed(label, points, crossed_areas, clearance)
                            and not (from_person and self._leaves_a_word_alone(edge, label))
                        )

                    label, fits = outside(clearance)
                    if unwritten and not fits:
                        tight, fits = outside(TIGHT_LINE_ROOM)
                        label = tight if fits else label
                    clear = True
                    # Boxes placed by hand against others stay where they are.
                    may_push = from_person or ends <= unplaced or _is_direct(edge, by_id)
                    alone = label is not None and self._leaves_a_word_alone(edge, label)
                    if may_push and not fits:
                        push = self._push(edge, i, a, b, crossed_areas, points, clearance)
                        if push is not None:
                            pushes.append(push)
                            pushed = True
                    if alone and not may_push:
                        label = None
                    if label is None and may_push and ends & by_hand:
                        message = (
                            "no room outside the boundary for the label of"
                            f" {edge.source} -> {edge.target}"
                        )
                        warnings.append(RouteWarning(message, i))
                if label is None:
                    label, clear = self._place_label(
                        edge, points, taken, boundaries, part, between, names, clearance, avoid
                    )
                    if unwritten and len(points) == 2 and not pushed:
                        alone = self._leaves_a_word_alone(edge, label)
                        fits = clear and not alone and _is_on(label.rect, *points)
                        push = None if fits else self._push_apart(
                            edge, i, a, b, boundaries, points, between
                        )
                        if push is not None:
                            pushes.append(push)
                taken.add(edge.label, label.rect)
                hidden = [id for id, name in names.items() if _covers(label.rect, name)]
                if clear and hidden:
                    message = (
                        f"label of {edge.source} -> {edge.target} covers the name of"
                        f" {named(hidden[0])}"
                    )
                    warnings.append(RouteWarning(message, i))
                other = lines.first_overlap(grown(label.rect, LABEL_PADDING), skip=(str(i),))
                if clear and other is not None and not _same_ends(edge, edges[int(other)]):
                    message = f"label of {_arrow(edge)} covers the arrow {_arrow(edges[int(other)])}"
                    warnings.append(RouteWarning(message, i))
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
            routes.append(Route(edge.source, edge.target, points, label, jumps[i]))
        return Routes(tuple(routes), tuple(warnings), tuple(pushes))

    def _go_around(
        self,
        drawn: _Drawing,
        plans: list[_Plan],
        paths: list[tuple[Point, ...]],
        steps: dict[int, _Step],
        names: Mapping[str, Rect],
    ) -> None:
        """Changes ``plans``, ``paths`` and ``steps`` for the arrows that ``_Drawing.blocked`` finds."""
        around = set(drawn.blocked(paths)[:MAX_AROUND])
        if not around:
            return
        first = list(paths)
        # Without them the others spread anew over the sides, which can put one across a box.
        for _ in range(MAX_ROUNDS):
            paths[:], new = drawn.paths(plans, around)
            more = set(drawn.blocked(paths)[: MAX_AROUND - len(around)]) - around
            if not more:
                break
            around |= more
        steps.clear()
        steps.update(new)
        detours = Detours(drawn.placed, drawn.bodies, drawn.boundaries, names.values())
        for edge, points in zip(drawn.edges, paths):
            if points:
                detours.add(edge.source, edge.target, points)
        for i in sorted(around, key=lambda i: (_length(first[i][0], first[i][-1]), i)):
            edge = drawn.edges[i]
            found = detours.find(edge.source, edge.target)
            if found is None:
                paths[i] = first[i]
            else:
                paths[i], *sides = found
                plans[i] = (False, *sides)
            detours.add(edge.source, edge.target, paths[i])

    def _push(
        self,
        edge: LayoutEdge,
        index: int,
        a: Rect,
        b: Rect,
        crossed: Sequence[Rect],
        points: Sequence[Point],
        clearance: float,
    ) -> Push | None:
        """The room the label lacks between the outermost ``crossed`` around one end and the
        other end, or the one around that."""
        source_area, target_area = _outermost(a, crossed), _outermost(b, crossed)
        if target_area is not None:
            box, area = source_area or a, target_area
            near, far = points[:2]
        else:
            assert source_area is not None
            # The arrowhead is at the target.
            box, area, clearance = b, source_area, max(ARROW_CLEARANCE, clearance)
            near, far = points[:-3:-1]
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
        between: Sequence[Rect],
    ) -> Push | None:
        """The room the label lacks in the longest part outside every boundary and box the
        arrow crosses."""
        crossed = [area for area in boundaries if _inside(a, area) != _inside(b, area)]
        crossed.extend(between)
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

    def _leaves_a_word_alone(self, edge: LayoutEdge, label: PlacedLabel) -> bool:
        return _lone_lines(label.text) > self._fewest_lone_lines(edge)

    def _fewest_lone_lines(self, edge: LayoutEdge) -> int:
        return _lone_lines(self._wrap_label(edge.label, MAX_LABEL_WIDTH))

    def _room_along(self, edge: LayoutEdge, ends: float, space: float) -> float:
        """The shortest that leaves no more words alone on a line than the full width does."""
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
        names: Mapping[str, Rect],
        clearance: float,
        avoid: Sequence[_CoversArrow],
    ) -> PlacedLabel | None:
        """On the longest part outside every boundary in ``crossed`` that has a clear slot."""
        parts = [
            piece
            for p, q in zip(points, points[1:])
            for piece in _pieces(p, q, boundaries)
            if not any(_holds(area, piece) for area in crossed)
        ]
        parts.sort(key=lambda s: -_length(*s))
        margins = (LABEL_PADDING + OUTLINE, 0.0)
        full: set[tuple[Point, Point, float, bool]] = set()
        for covered, margin in [(c, m) for c in (*avoid, None) for m in margins]:
            for p, q in parts:
                cut = q not in points and (p not in points or p == points[0])
                label = self._clear_slot(
                    edge, p, q, cut, taken, boundaries, names.values(), margin, clearance, covered, full
                )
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
        names: Collection[Rect],
        margin: float,
        clearance: float,
        covers_arrow: _CoversArrow | None,
        full: set[tuple[Point, Point, float, bool]],
        narrow: bool = False,
    ) -> PlacedLabel | None:
        """``margin`` is how far the label stays from the boxes and labels in ``taken``. With
        ``covers_arrow`` it may slide along its line, to a spot where it covers no arrow. A part
        where ``taken`` leaves no slot is added to ``full``, and has none without ``covers_arrow``
        or with another one."""
        key = (p, q, margin, narrow)
        if key in full:
            return None
        any_free = False
        block, candidates = self._label_slots(edge, p, q, cut, clearance, narrow)
        if covers_arrow is not None:
            candidates = chain(candidates, _slid(candidates[0], p, q, cut))
        for rect in candidates:
            if taken.hits(rect, margin):
                continue
            any_free = True
            if (
                not any(
                    _straddles(grown(rect, LABEL_PADDING + OUTLINE), area) for area in boundaries
                )
                and not any(_covers(rect, name) for name in names)
                and (covers_arrow is None or not covers_arrow(rect))
            ):
                return PlacedLabel(rect, block)
        if not any_free:
            full.add(key)
        return None

    def _place_label(
        self,
        edge: LayoutEdge,
        points: Sequence[Point],
        taken: Grid,
        boundaries: Sequence[Rect],
        part: tuple[Point, Point] | None,
        between: Sequence[Rect],
        names: Mapping[str, Rect],
        clearance: float,
        avoid: Sequence[_CoversArrow],
    ) -> tuple[PlacedLabel, bool]:
        """``taken`` holds the nodes and the labels placed before; False means no slot is clear.
        A slot that only covers another arrow or a name still counts as clear, after all the
        others."""
        p, q = part or max(
            zip(points, points[1:]), key=lambda s: _length(*s)
        )
        # Boundary lines cut the segment into pieces; try them from the source
        # side on, so an arrow from a person keeps its label outside the system.
        # The boxes it crosses cut it too, but only when no whole piece is clear.
        pieces = _pieces(p, q, boundaries)
        if between:
            outside = [
                piece
                for piece in _pieces(p, q, [*boundaries, *between])
                if not any(_holds(box, piece) for box in between)
            ]
            pieces += sorted(outside, key=lambda s: -_length(*s))[:3]
        ends = {p, q, *points}
        elsewhere = [
            piece
            for a, b in sorted(zip(points, points[1:]), key=lambda s: -_length(*s))
            if (a, b) != (p, q)
            for piece in _pieces(a, b, boundaries)
        ]
        off_edges = LABEL_PADDING + OUTLINE
        fits = ((off_edges, False), (off_edges, True), (0.0, False))
        passes = [(names.values(), *fit, c) for c in (*avoid, None) for fit in fits]
        if names:
            passes.append(((), 0.0, False, None))
        full: set[tuple[Point, Point, float, bool]] = set()
        for avoided, margin, narrow, covered in passes:
            for a, b in (*pieces, *elsewhere) if covered is not None else pieces:
                if narrow and not _may_narrow(a, b):
                    continue
                cut = b not in ends and (a not in ends or a == points[0])
                label = self._clear_slot(
                    edge, a, b, cut, taken, boundaries, avoided, margin, clearance, covered, full, narrow
                )
                if label is not None:
                    return label, True
        block, candidates = self._label_slots(edge, p, q)
        return PlacedLabel(candidates[0], block), False

    def _label_slots(
        self,
        edge: LayoutEdge,
        p: Point,
        q: Point,
        cut: bool = False,
        clearance: float = LINE_CLEARANCE,
        narrow: bool = False,
    ) -> tuple[TextBlock, tuple[Rect, ...]]:
        """Slots come best first. A ``cut`` segment ends at a boundary line and holds no
        arrowhead or bend; the text wraps to stay ``clearance`` from its ends, if no more
        words are left alone. A ``narrow`` label is wrapped to stand between the boxes at the
        ends of a level segment, unless that breaks a word."""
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
        roomy = length - 2 * (LABEL_PADDING + clearance)
        if cut and horizontal and block.size.w > roomy >= MIN_LABEL_WIDTH:
            narrower = self._wrap_label(edge.label, round(roomy, 6))
            if narrower.size.w <= roomy and _lone_lines(narrower) <= _lone_lines(block):
                block = narrower
        beside = False
        between = _between(length)
        if narrow and block.size.w > between:
            narrower = self._wrap_label(edge.label, round(between, 6))
            if _words(narrower) == _words(block):
                block, beside = narrower, True
        w, h = block.size.w, block.size.h
        mid = Point((p.x + q.x) / 2, (p.y + q.y) / 2)
        on_line = Rect(mid.x - w / 2, mid.y - h / 2, w, h)
        sideways = (
            Rect(mid.x - w - LABEL_GAP, mid.y - h / 2, w, h),
            Rect(mid.x + LABEL_GAP, mid.y - h / 2, w, h),
        )
        across = (
            Rect(mid.x - w / 2, mid.y - h - LABEL_GAP, w, h),
            Rect(mid.x - w / 2, mid.y + LABEL_GAP, w, h),
        )
        clearance = LINE_CLEARANCE if cut else ARROWHEAD
        if beside or (w if horizontal else h) > length - 2 * (LABEL_PADDING + clearance):
            # On the line it would hide the arrowhead, or touch what the arrow ends at.
            return block, (*across, on_line) if horizontal else (*sideways, on_line)
        return block, (on_line, *sideways, *across)

    def _plan(
        self,
        placed: Mapping[str, Rect],
        bodies: Mapping[str, Rect],
        columns: Mapping[str, int],
        edge: LayoutEdge,
        obstacles: Grid,
        boundaries: Sequence[Rect],
    ) -> _Plan:
        a, b = placed[edge.source], placed[edge.target]
        body_a, body_b = bodies[edge.source], bodies[edge.target]

        def clear(source_side: Side, target_side: Side) -> bool:
            ends = _midpoint_coord(body_a, source_side), _midpoint_coord(body_b, target_side)
            return not obstacles.is_crossed(_path(a, b, source_side, target_side, *ends))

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
        first = None
        for sides in candidates:
            if not clear(*sides):
                continue
            ends = _midpoint_coord(body_a, sides[0]), _midpoint_coord(body_b, sides[1])
            if not along(_path(a, b, *sides, *ends), boundaries):
                return (False, *sides)
            first = first or sides
        return (False, *(first or candidates[0]))


_CoversArrow = Callable[[Rect], bool]


def _arrow(edge: LayoutEdge) -> str:
    return f"{edge.source} -> {edge.target}"


def _same_ends(edge: LayoutEdge, other: LayoutEdge) -> bool:
    return {edge.source, edge.target} == {other.source, other.target}


def _slid(slot: Rect, p: Point, q: Point, cut: bool) -> Iterator[Rect]:
    """``slot`` along the line from its middle outwards, clear of the ends."""
    level = p.y == q.y
    size = slot.w if level else slot.h
    ends = LABEL_PADDING + (LINE_CLEARANCE if cut else ARROWHEAD)
    room = _length(p, q) / 2 - size / 2 - ends
    middle = Point((p.x + q.x) / 2 - slot.w / 2, (p.y + q.y) / 2 - slot.h / 2)
    step = max(SLIDE_STEP, room / MAX_SLIDES)
    offsets = [n * step * way for n in range(1, int(max(room, 0) // step) + 1) for way in (1, -1)]
    return (
        Rect(middle.x + by, middle.y, slot.w, slot.h) if level else Rect(middle.x, middle.y + by, slot.w, slot.h)
        for by in offsets
    )


def _beside(part: Rect, level: bool) -> Rect:
    """What a line so near ``part`` that the two look like one overlaps."""
    if level:
        return Rect(part.x + NEAR_LINE, part.y - NEAR_LINE, part.w - 2 * NEAR_LINE, 2 * NEAR_LINE)
    return Rect(part.x - NEAR_LINE, part.y + NEAR_LINE, 2 * NEAR_LINE, part.h - 2 * NEAR_LINE)


def _body(rect: Rect, shape: str) -> Rect:
    """The part whose left and right sides an arrow can meet."""
    head = head_height(shape, rect.w)
    return Rect(rect.x, rect.y + head, rect.w, rect.h - head)


def _drawn_end(rect: Rect, shape: str, side: Side, point: Point) -> Point:
    coord = point.x if side in (Side.TOP, Side.BOTTOM) else point.y
    inset = outline_inset(shape, rect, side, coord)
    return _step(point, side, -inset) if inset else point


# (straight, source side, target side)
_Plan = tuple[bool, Side, Side]


@dataclass(frozen=True)
class _Step:
    points: tuple[Point, ...]
    label_part: tuple[Point, Point]


@dataclass(frozen=True)
class _Member:
    """``free`` is the outer box's body when no other arrow uses that side of it."""

    edge: int
    inward: bool
    outer: Point
    inner: Point
    free: Rect | None


class _Lines:
    """The arrows drawn so far, by index."""

    def __init__(self, paths: Sequence[tuple[Point, ...]]) -> None:
        self._grid = Grid()
        self._version = [0] * len(paths)
        for i, points in enumerate(paths):
            self._add(i, points)

    def _add(self, index: int, points: Sequence[Point]) -> None:
        for p, q in zip(points, points[1:]):
            self._grid.add(f"{index} {self._version[index]}", segment(p, q))

    def replace(self, index: int, points: Sequence[Point]) -> None:
        self._version[index] += 1
        self._add(index, points)

    def in_the_way(self, index: int, points: Sequence[Point]) -> int:
        """How many other arrows ``points`` crosses, and more for those it runs along."""
        count = 0
        for p, q in zip(points, points[1:]):
            part = segment(p, q)
            for id, other in self._grid.overlapping(grown(part, LANE_GAP / 2)):
                of, version = map(int, id.split())
                if of != index and version == self._version[of]:
                    count += SHARED_LINE if (part.h == 0) is (other.h == 0) else 1
        return count


@dataclass(frozen=True)
class _Drawing:
    placed: Mapping[str, Rect]
    bodies: Mapping[str, Rect]
    columns: Mapping[str, int]
    edges: Sequence[LayoutEdge]
    obstacles: Grid
    boundaries: Sequence[Rect]

    def paths(
        self, plans: Sequence[_Plan], skip: Collection[int]
    ) -> tuple[list[tuple[Point, ...]], dict[int, _Step]]:
        """By edge. Those in ``skip`` take no room and have no points."""
        placed, bodies, edges = self.placed, self.bodies, self.edges
        obstacles, boundaries = self.obstacles, self.boundaries
        ports = _spread_ports(bodies, edges, plans, skip)
        steps = _column_steps(bodies, self.columns, edges, plans, ports, skip)
        on_side: dict[tuple[str, Side], dict[int, float]] = {}
        for i, (edge, (_, *sides)) in enumerate(zip(edges, plans)):
            if i in skip:
                continue
            for id, side, end in zip((edge.source, edge.target), sides, ("source", "target")):
                if (i, end) in ports:
                    on_side.setdefault((id, side), {})[i] = ports[(i, end)]
        paths: list[tuple[Point, ...]] = []
        for i, (edge, (straight, source_side, target_side)) in enumerate(
            zip(edges, plans)
        ):
            if i in skip:
                paths.append(())
                continue
            a, b = placed[edge.source], placed[edge.target]
            body_a, body_b = bodies[edge.source], bodies[edge.target]
            step = steps.get(i)
            if step is not None and not obstacles.is_crossed(step.points):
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
                if path_crosses(points, [a, b]):
                    others = [
                        r for k, r in placed.items() if k not in (edge.source, edge.target)
                    ]
                    points = _detour(
                        a, b, source_side, target_side, exit_coord, entry_coord, others
                    )
            borders = [*boundaries, *(placed[id] for id in self._grazed(points, edge))]
            if borders and along(points, borders):
                points = _off_borders(
                    points,
                    (a, b),
                    (body_a, body_b),
                    borders,
                    [r for k, r in placed.items() if k not in (edge.source, edge.target)],
                    (
                        [at for k, at in on_side.get((edge.source, source_side), {}).items() if k != i],
                        [at for k, at in on_side.get((edge.target, target_side), {}).items() if k != i],
                    ),
                )
            paths.append(points)
        lines = _Lines(paths)
        for i, plan in enumerate(plans):
            if plan[0] and i not in skip:
                bent = self._to_middle(i, plan, ports, paths[i], lines)
                if bent != paths[i]:
                    paths[i] = bent
                    lines.replace(i, bent)
        return paths, steps

    def _to_middle(
        self,
        index: int,
        plan: _Plan,
        ports: Mapping[tuple[int, str], float],
        straight: tuple[Point, ...],
        lines: _Lines,
    ) -> tuple[Point, ...]:
        """``straight``, or a path with two bends if its arrowhead would be near a corner and
        that crosses no more arrows."""
        edge, (_, source_side, target_side) = self.edges[index], plan
        a, b = self.placed[edge.source], self.placed[edge.target]
        level = straight[0].y == straight[-1].y
        at = straight[0].y if level else straight[0].x
        target = self.bodies[edge.target]
        start, size = (target.top, target.h) if level else (target.left, target.w)
        if start + size / 6 - 0.01 <= at <= start + size * 5 / 6 + 0.01:
            return straight
        leave = ports.get((index, "source"), _midpoint_coord(self.bodies[edge.source], source_side))
        enter = ports.get((index, "target"), _midpoint_coord(target, target_side))
        bent = _path(a, b, source_side, target_side, leave, enter)
        if len(bent) != 4 or abs(leave - enter) < MIN_STEP:
            return straight
        first, last = (bent[0].x, bent[3].x) if level else (bent[0].y, bent[3].y)
        way = 1 if last > first else -1
        # Near the box inside more outlines, so the part outside them holds the label.
        depth = sum(_inside(a, area) for area in self.boundaries) - sum(
            _inside(b, area) for area in self.boundaries
        )
        turn = (first + last) / 2
        if depth and abs(last - first) > 2 * BEND_OFFSET:
            turn = first + way * BEND_OFFSET if depth > 0 else last - way * BEND_OFFSET
        best, least = straight, lines.in_the_way(index, straight)
        for step in range(MAX_LANES + 1):
            for by in dict.fromkeys((step * LANE_GAP, -step * LANE_GAP)):
                to = turn + by
                if min(abs(to - first), abs(last - to)) < ARROW_CLEARANCE or not (
                    min(first, last) < to < max(first, last)
                ):
                    continue
                moved = _moved(bent, 1, to)
                if self._is_near_a_box(moved, edge):
                    continue
                if along(moved, self.boundaries):
                    continue
                cost = lines.in_the_way(index, moved)
                if cost < least or (best is straight and cost == least):
                    best, least = moved, cost
        return best

    def _is_near_a_box(self, points: Sequence[Point], edge: LayoutEdge) -> bool:
        return any(
            id not in (edge.source, edge.target)
            for p, q in zip(points, points[1:])
            for id, _ in self.obstacles.overlapping(grown(segment(p, q), CLEARANCE - 0.1))
        )

    def blocked(self, paths: Sequence[tuple[Point, ...]]) -> list[int]:
        """The edges whose sides are not chosen and that cross a box, run along the side of one or
        run along another arrow, of which the first stays."""
        crossing = [
            i
            for i, (edge, points) in enumerate(zip(self.edges, paths))
            if not (edge.from_side or edge.to_side)
            and self._grazed(points, edge)
        ]
        return [*crossing, *self._doubled(paths, set(crossing))]

    def _grazed(self, points: Sequence[Point], edge: LayoutEdge) -> list[str]:
        """The other boxes it crosses or almost touches."""
        return [
            id
            for p, q in zip(points, points[1:])
            for id, _ in self.obstacles.overlapping(grown(segment(p, q), NEAR_LINE))
            if id not in (edge.source, edge.target)
        ]

    def _doubled(self, paths: Sequence[tuple[Point, ...]], gone: Collection[int]) -> list[int]:
        chosen = [bool(edge.from_side or edge.to_side) for edge in self.edges]
        lines = {True: Grid(), False: Grid()}
        doubled = []
        for i in sorted(range(len(paths)), key=lambda i: not chosen[i]):
            if i in gone:
                continue
            parts = [(p.y == q.y, segment(p, q)) for p, q in zip(paths[i], paths[i][1:])]
            if not chosen[i] and any(
                next(lines[level].overlapping(_beside(part, level)), None) for level, part in parts
            ):
                doubled.append(i)
                continue
            for level, part in parts:
                lines[level].add(str(i), part)
        return doubled


def _column_steps(
    bodies: Mapping[str, Rect],
    columns: Mapping[str, int],
    edges: Sequence[LayoutEdge],
    plans: Sequence[_Plan],
    ports: Mapping[tuple[int, str], float],
    skip: Collection[int],
) -> dict[int, _Step]:
    """By edge, the paths between neighbouring columns: from the middle of the outer box to
    a bend near the inner one, or straight across when the two are about level."""
    sides: dict[tuple[str, Side], list[_Member]] = {}
    for i, (edge, (straight, source_side, target_side)) in enumerate(zip(edges, plans)):
        column, other = columns.get(edge.source), columns.get(edge.target)
        if i in skip or column is None or other is None or abs(column - other) != 1:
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


def _nest(
    ordered: list[tuple[float, int, str]],
    node: str,
    side: Side,
    placed: Mapping[str, Rect],
    edges: Sequence[LayoutEdge],
    plans: Sequence[_Plan],
) -> None:
    """Of the arrows with one bend that turn the same way, the one that turns first goes nearest
    to where they turn, or it would cross the others."""
    middle = _midpoint_coord(placed[node], side)
    outward = Side.LEFT if side in (Side.TOP, Side.BOTTOM) else Side.TOP

    def reach(member: tuple[float, int, str]) -> float:
        _, i, end = member
        other = edges[i].target if end == "source" else edges[i].source
        return abs(_midpoint_coord(placed[other], outward) - _midpoint_coord(placed[node], outward))

    def bends_once(member: tuple[float, int, str]) -> bool:
        straight, source_side, target_side = plans[member[1]]
        return not straight and _perpendicular(source_side) != _perpendicular(target_side)

    for before in (True, False):
        slots = [
            n for n, m in enumerate(ordered) if bends_once(m) and m[0] != middle and (m[0] < middle) is before
        ]
        turning = sorted((ordered[n] for n in slots), key=reach, reverse=not before)
        for n, member in zip(slots, turning):
            ordered[n] = member


def _spread_ports(
    placed: Mapping[str, Rect],
    edges: Sequence[LayoutEdge],
    plans: Sequence[_Plan],
    skip: Collection[int],
) -> dict[tuple[int, str], float]:
    """By (edge, end), over the middle two thirds of each shared side, ordered by the
    position of the other end."""
    groups: dict[tuple[str, Side], list[tuple[float, int, str]]] = {}
    for i, (edge, (_, source_side, target_side)) in enumerate(zip(edges, plans)):
        if i in skip:
            continue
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
        gaps = len(members) - 1
        ordered = sorted(members, key=lambda m: (m[0], m[1]))
        _nest(ordered, node, side, placed, edges, plans)
        for n, (_, i, end) in enumerate(ordered):
            # 1/6 + n * (2/3) / gaps, kept as one division to avoid float noise
            ports[(i, end)] = start + length * (gaps + 4 * n) / (6 * gaps)
    return ports
