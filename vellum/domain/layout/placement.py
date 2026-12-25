from __future__ import annotations

from collections.abc import Callable, Collection, Iterator, Sequence
from dataclasses import replace

from vellum.domain.layout.errors import BoundariesOverlap, BoundaryOverlap, LayoutError, NodeOverlap
from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.grid import Grid, overlaps
from vellum.domain.layout.metrics import BOUNDARY_LABEL_INSET, MIN_BOX_WIDTH, head_height
from vellum.domain.layout.problem import (
    AlignedConstraint,
    Alignment,
    Axis,
    AxisConstraint,
    Direction,
    DirectionalConstraint,
    LayoutBoundary,
    LayoutEdge,
    LayoutNode,
    LayoutProblem,
)
from vellum.domain.layout.scene import Placements, Push

BOUNDARY_PADDING = 80.0
ROOT_GAP = 80.0
ROW_GAP = 180.0
OUTSIDE_GAP = 100.0  # as below a box, so that the rows inside and outside a system line up
TIGHT_GAP = 150.0  # for a gap that is not written, where a larger one does not fit
COLUMN_GAP = 230.0
# How often gaps may grow to clear boundaries, since one that moves can reach another.
MAX_CLEARINGS = 10


def _effective(node: LayoutNode, axis: Axis) -> AxisConstraint | None:
    """A lone directional constraint on the other axis centers this one on the same target."""
    own, other = (node.x, node.y) if axis is Axis.X else (node.y, node.x)
    if own is not None:
        return own
    if isinstance(other, DirectionalConstraint):
        alignment = Alignment.CENTER if axis is Axis.X else Alignment.MIDDLE
        return AlignedConstraint(alignment, other.target)
    return None


def _middle(node: LayoutNode) -> float:
    """From the node's top to the middle of its body."""
    return (head_height(node.shape, node.size.w) + node.size.h) / 2


def _row_middles(stacks: list[list[LayoutNode]]) -> list[float]:
    """The middles, around 0, of rows that hold the n-th box of every stack."""
    middles: list[float] = []
    below = 0.0
    for row in zip(*stacks):
        above = max(_middle(n) for n in row)
        middles.append(middles[-1] + below + ROOT_GAP + above if middles else 0.0)
        below = max(n.size.h - _middle(n) for n in row)
    return [m - middles[-1] / 2 for m in middles]


def _in_order(wanted: list[float]) -> list[float]:
    """The nearest to ``wanted``, by the sum of the distances, of which none is less than the one
    before. Those that would be are the same as the middle one of them, or the first of the two."""
    runs: list[list[float]] = []
    for value in wanted:
        run = [value]
        while runs and _upper_middle(runs[-1]) > _upper_middle(run):
            run = sorted(runs.pop() + run)
        runs.append(run)
    return [_upper_middle(run) for run in runs for _ in run]


def _upper_middle(ordered: list[float]) -> float:
    return ordered[len(ordered) // 2]


class _Nesting:
    def __init__(self, problem: LayoutProblem) -> None:
        boundaries = problem.boundaries
        parents = {b.id: b.parent for b in boundaries}
        self._around: dict[str, tuple[str, ...]] = {}
        self._members: dict[str, list[str]] = {b.id: [] for b in boundaries}
        self._contents: dict[str, list[str]] = {b.id: list(b.members) for b in boundaries}
        for b in boundaries:
            around: list[str] = []
            parent = b.parent
            while parent is not None:
                around.append(parent)
                parent = parents[parent]
            self._around[b.id] = tuple(reversed(around))
            if b.parent is not None:
                self._contents[b.parent].append(b.id)
            for member in b.members:
                self._around[member] = (*self._around[b.id], b.id)
                for id in self._around[member]:
                    self._members[id].append(member)
        self._spare = {
            n.id: (MIN_BOX_WIDTH - n.size.w) / 2
            for n in problem.nodes
            if n.shape == "person" and n.size.w < MIN_BOX_WIDTH and n.id in self._around
        }
        self.most_spare = max(self._spare.values(), default=0.0)
        self.boundaries = tuple(parents)
        self.empty = tuple(b for b in boundaries if not self._contents[b.id])
        self._innermost_first = sorted(
            self._contents, key=lambda id: len(self._around[id]), reverse=True
        )

    def around(self, id: str) -> tuple[str, ...]:
        """Outermost first."""
        return self._around.get(id, ())

    def members(self, boundary: str) -> list[str]:
        """At any depth."""
        return self._members[boundary]

    def apart(self, one: str, other: str) -> tuple[str, str]:
        """The outermost boundary around each that is not around the other, or the node itself."""
        ours, theirs = self.around(one), self.around(other)
        return (
            next((id for id in ours if id not in theirs), one),
            next((id for id in theirs if id not in ours), other),
        )

    def lines_between(self, one: str, other: str) -> int:
        return len(set(self.around(one)).symmetric_difference(self.around(other)))

    def spare(self, id: str) -> float:
        """The extra room a boundary leaves on each side of a person narrower than any box, so
        that a box placed above or below them does not move its line."""
        return self._spare.get(id, 0.0)

    def held(self, id: str, rect: Rect) -> Rect:
        """What the boundaries around ``id`` keep their padding from."""
        return _grown(rect, self.spare(id), 0.0)

    def room_between(self, one: str, other: str) -> float:
        """What the boundary lines between two boxes that are side by side take."""
        ours, theirs = self.apart(one, other)
        room = self.lines_between(one, other) * BOUNDARY_PADDING
        return room + sum(self.spare(id) for id, own in ((one, ours), (other, theirs)) if id != own)

    def grouped(self, ids: list[str]) -> list[str]:
        """The contents of each boundary go together, where its first one is."""
        first: dict[str, int] = {}
        for index, id in enumerate(ids):
            for around in (*self.around(id), id):
                first.setdefault(around, index)
        return sorted(ids, key=lambda id: [first[a] for a in (*self.around(id), id)])

    def enclose(self, rects: dict[str, Rect]) -> dict[str, Rect]:
        """``rects`` holds nodes and empty boundaries."""
        areas: dict[str, Rect] = {}
        for id in self._innermost_first:
            contents = [
                areas[c] if c in areas else self.held(c, rects[c])
                for c in self._contents[id]
                if c in areas or c in rects
            ]
            if contents:
                areas[id] = _enclose(contents)
            elif id in rects:
                areas[id] = rects[id]
        return areas


def _empty_size(boundary: LayoutBoundary) -> Size:
    label = boundary.text.size
    return Size(label.w + 2 * BOUNDARY_LABEL_INSET, label.h + 2 * BOUNDARY_LABEL_INSET)


class _Settled:
    """The boxes that already have their place, and the outlines around them."""

    def __init__(self, nesting: _Nesting) -> None:
        self._nesting = nesting
        self._grid = Grid()
        self._deepest = 0
        self._areas: dict[str, Rect] = {}
        self._outside: dict[str, list[Rect]] = {id: [] for id in nesting.boundaries}

    def add(self, rects: dict[str, Rect]) -> None:
        self._areas = self._grown(rects)
        for id, rect in rects.items():
            around = self._nesting.around(id)
            self._deepest = max(self._deepest, len(around))
            self._grid.add(id, rect)
            for boundary, outside in self._outside.items():
                if boundary not in around and boundary != id:
                    outside.append(rect)

    def way_right(self, head: str, rects: dict[str, Rect]) -> float:
        """How far ``rects`` have to move to be clear, 0 when they are."""
        right = 0.0
        for id, rect in rects.items():
            around = self._nesting.around(id)
            space = ROW_GAP if id == head else ROOT_GAP
            most = (self._deepest + len(around)) * BOUNDARY_PADDING
            reach = space + most + 2 * self._nesting.most_spare
            for other, there in self._grid.overlapping(_grown(rect, reach, most)):
                lines = self._nesting.lines_between(id, other) * BOUNDARY_PADDING
                gap = space + self._nesting.room_between(id, other)
                if overlaps(rect, _grown(there, gap - 0.5, lines)):
                    right = max(right, there.right + gap - rect.left)
            for boundary, area in self._areas.items():
                if boundary not in around and overlaps(rect, area):
                    right = max(right, area.right + ROOT_GAP - rect.left)
        return right

    def closes_in(self, rects: dict[str, Rect]) -> bool:
        """An outline that grows to hold ``rects`` would reach something that is not in it."""
        grown = self._grown(rects)
        for boundary in {b for id in rects for b in self._nesting.around(id)}:
            area = grown[boundary]
            if any(overlaps(rect, area) for rect in self._outside[boundary]):
                return True
            inside = {boundary, *self._nesting.around(boundary)}
            if any(
                other not in inside
                and boundary not in self._nesting.around(other)
                and overlaps(rect, area)
                for other, rect in grown.items()
            ):
                return True
        return False

    def _grown(self, rects: dict[str, Rect]) -> dict[str, Rect]:
        """The outlines, large enough to hold ``rects`` too."""
        areas = dict(self._areas)
        for id, rect in rects.items():
            for level, boundary in enumerate(reversed(self._nesting.around(id)), start=1):
                area = _enclose([self._nesting.held(id, rect)], level)
                known = areas.get(boundary)
                areas[boundary] = area if known is None else _enclose([known, area], 0)
        return areas


class _Solver:
    def __init__(self, problem: LayoutProblem, nesting: _Nesting) -> None:
        self._nodes = {n.id: n for n in problem.nodes}
        self._nesting = nesting
        self._resolved: dict[tuple[str, Axis], float] = {}
        self._empty_sizes = {b.id: _empty_size(b) for b in nesting.empty}
        self.empty: dict[str, Rect] = {}
        self._new: list[str] = []
        self._settled: dict[str, Rect] = {}
        self._lay_columns()
        row = [
            n.id for n in problem.nodes if n.x is None and n.y is None and n.column is None
        ]
        row.extend(self._empty_sizes)
        placed = any(n.x or n.y for n in problem.nodes)
        if problem.beside is not None and (problem.grouped or not placed):
            self._arrange(problem.beside, problem)
            return
        if not problem.grouped:
            self._lay_row(row)
            return
        targets = {
            getattr(constraint, "target", None) for n in problem.nodes for constraint in (n.x, n.y)
        }
        self._new = [id for id in row if id not in targets] if placed else []
        new = set(self._new)
        self._lay_row(nesting.grouped([id for id in row if id not in new]), apart=True)
        rects = {id: self.rect(id) for id in self._nodes if id not in new}
        self._settled = nesting.enclose(rects)
        self._lay_below(rects)

    def grown_by(self, boundary: str, area: Rect) -> str | None:
        """The new box without which ``boundary`` would not reach ``area``."""
        settled = self._settled.get(boundary)
        if settled is not None and overlaps(settled, area):
            return None
        return next((id for id in self._new if boundary in self._nesting.around(id)), None)

    def _lay_below(self, rects: dict[str, Rect]) -> None:
        """One row inside each boundary that already has contents, from the innermost out."""
        areas = self._settled
        rows: dict[tuple[str, ...], list[str]] = {}
        for id in self._new:
            home = tuple(b for b in self._nesting.around(id) if b in areas)
            rows.setdefault(home, []).append(id)
        for home in sorted(rows, key=len, reverse=True):
            row = self._nesting.grouped(rows[home])
            lines = [len(self._nesting.around(id)) - len(home) for id in row]
            others = [*rects.values(), *(areas[b] for b in areas if b not in home)]
            left = areas[home[-1]].left + BOUNDARY_PADDING if home else min(r.left for r in others)
            self._lay_row(
                row,
                x=left + lines[0] * BOUNDARY_PADDING + self._nesting.spare(row[0]),
                y=max(r.bottom for r in others) + ROOT_GAP + max(lines) * BOUNDARY_PADDING,
                apart=True,
            )
            rects.update((id, self.empty.get(id) or self.rect(id)) for id in row)
            areas = self._nesting.enclose(rects)

    def _arrange(self, people: tuple[str, ...], problem: LayoutProblem) -> None:
        """What has no placement: ``people`` in a column, the rest in a row level with the first
        of them, and what is outside every system in a column on the right. A person whose spot
        is taken moves down and a box of the row moves right, with what is placed against it."""
        free = {
            axis: [n.id for n in self._nodes.values() if n.column is None and not _effective(n, axis)]
            for axis in Axis
        }
        others = [id for id in (*self._nodes, *self._empty_sizes) if id not in people]
        if not others:
            people = ()
        outside: dict[str, list[str]] = {}
        if any(b.kind != "group" for b in problem.boundaries):
            outside = self._outside([id for id in free[Axis.X] if id not in people], people)
        later = {id for group in outside.values() for id in group}
        stack = [id for id in free[Axis.Y] if id in people]
        row = [id for id in free[Axis.X] if id not in people and id not in outside]
        row = self._nesting.grouped([*row, *self._empty_sizes])
        column = [id for id in free[Axis.X] if id in people]
        width = max((self._nodes[id].size.w for id in column), default=0.0)
        for id in column:
            self._resolved[(id, Axis.X)] = (width - self._nodes[id].size.w) / 2
        for id in free[Axis.Y]:
            self._resolved[(id, Axis.Y)] = -_middle(self._nodes[id])
        for id in (*row, *outside):
            if id in self._nodes:
                self._resolved[(id, Axis.X)] = 0.0
            else:
                size = self._empty_sizes[id]
                self.empty[id] = Rect(0.0, -size.h / 2, size.w, size.h)
        for id in self._nodes:
            self.rect(id)

        moving = {id for ids in map(self._groups(Axis.X, row).get, row) for id in ids}
        self._stack_down(stack, self._nodes.keys() - moving - later)
        self._line_up(row, width if column else None, later)
        rects = self._laid(skip=later.union(self._new))
        self._settled = self._nesting.enclose(rects)
        self._lay_below(rects)
        if outside:
            self._lay_outside(outside, rects, problem.edges)

    def _outside(self, free: list[str], people: Collection[str]) -> dict[str, list[str]]:
        """Each box outside every system with what is placed against it, if that is outside too."""
        heads = [id for id in free if id in self._nodes and not self._nesting.around(id)]
        across, down = self._groups(Axis.X, heads), self._groups(Axis.Y, heads)
        return {
            id: across[id]
            for id in heads
            if across[id] == down[id]
            and not any(self._nesting.around(m) or m in people for m in across[id])
        }

    def _lay_outside(
        self,
        groups: dict[str, list[str]],
        rects: dict[str, Rect],
        edges: Sequence[LayoutEdge],
    ) -> None:
        """Each level with the middle of the boxes it is connected to, or close to it when others
        are in the way. Of two that would be equally high, the one with the first arrow goes on
        top."""
        ends: dict[str, list[float]] = {id: [] for id in groups}
        first: dict[str, int] = {}
        for index, edge in enumerate(edges):
            for id, other in ((edge.source, edge.target), (edge.target, edge.source)):
                if id in ends and other in rects and self._nesting.around(other):
                    ends[id].append(rects[other].top + _middle(self._nodes[other]))
                    first.setdefault(id, index)
        level = {id: (min(at) + max(at)) / 2 if at else 0.0 for id, at in ends.items()}
        heads = sorted(groups, key=lambda id: (round(level[id], 3), first.get(id, len(edges))))
        frames = {id: _enclose([self.rect(m) for m in groups[id]], 0) for id in heads}
        start = max(area.right for area in self._nesting.enclose(rects).values()) + ROW_GAP
        width = max(self._nodes[id].size.w for id in heads)
        taken = Grid()
        for id, rect in rects.items():
            if not self._nesting.around(id):
                taken.add(id, rect)
        # From the middle of the first one, when all stand as close as they can.
        offsets = [0.0]
        for id, following in zip(heads, heads[1:]):
            offsets.append(offsets[-1] + frames[id].bottom - frames[following].top + OUTSIDE_GAP)
        tops = _in_order([level[id] - offset for id, offset in zip(heads, offsets)])
        bottom = float("-inf")
        for id, top, offset in zip(heads, tops, offsets):
            x = max(start + (width - self._nodes[id].size.w) / 2, start - frames[id].left)
            frame = frames[id].moved(x, max(top + offset, bottom - frames[id].top))
            while hit := taken.first_overlap(_grown(frame, ROOT_GAP - 0.5, ROOT_GAP - 0.5)):
                frame = frame.moved(dy=rects[hit].bottom + ROOT_GAP - frame.top)
            down = frame.top - frames[id].top
            for member in groups[id]:
                self._resolved[(member, Axis.X)] += x
                self._resolved[(member, Axis.Y)] += down
            bottom = frame.bottom + OUTSIDE_GAP

    def _root(self, id: str, axis: Axis) -> str:
        """The box that ``id`` moves with along ``axis``."""
        while target := getattr(_effective(self._nodes[id], axis), "target", None):
            id = target
        return id

    def _laid(self, skip: Collection[str]) -> dict[str, Rect]:
        rects = {id: self.rect(id) for id in self._nodes if id not in skip}
        return rects | {id: rect for id, rect in self.empty.items() if id not in skip}

    def _groups(self, axis: Axis, heads: Collection[str]) -> dict[str | None, list[str]]:
        """What moves along ``axis`` with each of ``heads``, that box first; None for the rest."""
        groups: dict[str | None, list[str]] = {id: [id] for id in heads}
        for id in self._nodes:
            root = self._root(id, axis)
            if id != root or id not in heads:
                groups.setdefault(root if root in heads else None, []).append(id)
        return groups

    def _stack_down(self, stack: list[str], ids: Collection[str]) -> None:
        """Only ``ids`` have their x yet, so only they can be in the way."""
        groups = self._groups(Axis.Y, stack)
        settled = [id for id in groups.get(None, ()) if id in ids]
        y = float("-inf")
        for person in stack:
            group = groups[person]
            known = [id for id in group if id in ids]
            down = max(0.0, y - self.rect(person).top)
            while down:
                for id in group:
                    self._resolved[(id, Axis.Y)] += down
                down = max(
                    (
                        self.rect(other).bottom + ROOT_GAP - self.rect(id).top
                        for id in known
                        for other in settled
                        if overlaps(self.rect(id), self.rect(other))
                    ),
                    default=0.0,
                )
            settled.extend(known)
            y = self.rect(person).bottom + ROOT_GAP

    def _line_up(self, row: list[str], x: float | None, later: Collection[str]) -> None:
        """``x`` is where the column on the left ends, if there is one. ``later`` has no place yet."""
        groups = self._groups(Axis.X, row)
        settled = _Settled(self._nesting)
        settled.add({id: self.rect(id) for id in groups.get(None, ()) if id not in later})
        previous: str | None = None
        for id in row:
            group = groups[id]
            if previous is not None:
                left = self._area(previous).right + ROW_GAP + self._nesting.room_between(previous, id)
            elif x is not None:
                lines = len(self._nesting.around(id)) * BOUNDARY_PADDING
                left = x + ROW_GAP + lines + self._nesting.spare(id)
            else:
                left = 0.0
            rects = {member: self._area(member).moved(dx=left) for member in group}
            while right := settled.way_right(id, rects):
                left += right
                rects = {member: rect.moved(dx=right) for member, rect in rects.items()}
            if len(group) == 1 and settled.closes_in(rects):
                self._new.append(id)
                continue
            for member in group:
                if member in self._nodes:
                    self._resolved[(member, Axis.X)] += left
                else:
                    self.empty[member] = rects[member]
            settled.add(rects)
            previous = id

    def _area(self, id: str) -> Rect:
        return self.rect(id) if id in self._nodes else self.empty[id]

    def _lay_columns(self) -> None:
        """Unplaced boxes are stacked around y = 0. One whose spot is taken moves down, and so
        does what is placed against it."""
        columns: dict[int, list[LayoutNode]] = {}
        for n in self._nodes.values():
            if n.column is not None:
                columns.setdefault(n.column, []).append(n)
        x = 0.0
        stacks: dict[int, list[LayoutNode]] = {}
        for column, nodes in sorted(columns.items()):
            width = max(n.size.w for n in nodes)
            stacks[column] = [n for n in nodes if n.x is None and n.y is None]
            for n in nodes:
                if _effective(n, Axis.X) is None:
                    self._resolved[(n.id, Axis.X)] = x + (width - n.size.w) / 2
            x += width + COLUMN_GAP

        taken = Grid()
        riders = self._riders(columns)
        laid = set(riders.pop(None, ()))
        for id in laid:
            taken.add(id, self.rect(id))
        for column in sorted(stacks, key=lambda c: (c != 1, c)):
            stack = stacks[column]
            level = [s for c, s in stacks.items() if s == columns[c] and len(s) == len(stack)]
            middles = self._free_levels(column, columns, laid) or _row_middles(
                level if stack == columns[column] else [stack]
            )
            y = float("-inf")
            for n, middle in zip(stack, middles):
                self._resolved[(n.id, Axis.Y)] = max(y, middle - _middle(n))
                group = [n.id, *riders.get(n.id, ())]
                while down := self._way_down(group, taken):
                    for id in group:
                        self._resolved[(id, Axis.Y)] += down
                for id in group:
                    taken.add(id, self.rect(id))
                laid.update(group)
                y = self.rect(n.id).bottom + ROOT_GAP
            if column != 1:
                self._centre(columns[column], {id for n in stack for id in riders.get(n.id, ())})

    def _centre(self, column: Sequence[LayoutNode], riders: Collection[str]) -> None:
        """Around y = 0, if nothing in ``column`` or placed against it is held elsewhere."""
        placed = {n.id for n in column if n.x or n.y}
        if not placed or placed != set(riders):
            return
        rects = [self.rect(n.id) for n in column]
        if max(r.left for r in rects) >= min(r.right for r in rects):
            return
        middles = [r.top + _middle(n) for n, r in zip(column, rects)]
        off = (min(middles) + max(middles)) / 2
        for n in column:
            self._resolved[(n.id, Axis.Y)] -= off

    def _free_levels(
        self, column: int, columns: dict[int, list[LayoutNode]], laid: set[str]
    ) -> list[float] | None:
        """The middles of the boxes across the scope from ``column`` that have none beside them
        yet, if there are exactly as many as the unplaced boxes of ``column``."""
        if column == 1 or 1 not in columns:
            return None
        across = columns.get(2 - column, [])
        if any(n.id not in laid for n in (*columns[1], *across)):
            return None
        scope = self.rect(columns[1][0].id)

        def on_side(node: LayoutNode, side: int) -> bool:
            rect = self.rect(node.id)
            return rect.right <= scope.left if side == 0 else rect.left >= scope.right

        def spans(node: LayoutNode) -> tuple[float, float]:
            return self.rect(node.id).top, self.rect(node.id).bottom

        beside = [n for n in columns[column] if n.id in laid and on_side(n, column)]
        levels = sorted(
            middle
            for n in across
            if on_side(n, 2 - column)
            for middle in [self.rect(n.id).top + _middle(n)]
            if not any(top <= middle <= bottom for top, bottom in map(spans, beside))
        )
        unplaced = [n for n in columns[column] if n.x is None and n.y is None]
        return levels if len(levels) == len(unplaced) else None

    def _riders(self, columns: dict[int, list[LayoutNode]]) -> dict[str | None, list[str]]:
        """By the unplaced box their height comes from, None for a fixed one."""
        roots: dict[str, str | None] = {}
        riders: dict[str | None, list[str]] = {}
        for node in (n for nodes in columns.values() for n in nodes if n.x or n.y):
            path: list[str] = []
            id: str | None = node.id
            while id is not None and id not in roots:
                constraint = _effective(self._nodes[id], Axis.Y)
                if constraint is None and self._nodes[id].x is None:
                    break
                if id in path:
                    raise ValueError(f"placement cycle through '{id}'")
                path.append(id)
                id = getattr(constraint, "target", None)
            root = roots.get(id, id) if id is not None else None
            roots.update((step, root) for step in path)
            riders.setdefault(root, []).append(node.id)
        return riders

    def _way_down(self, group: list[str], taken: Grid) -> float:
        """0 when clear. The first box, the unplaced one, also keeps the gap of a column."""
        down = 0.0
        for id in group:
            rect = self.rect(id)
            gap = ROOT_GAP - 0.5 if id == group[0] else 0.0
            hit = taken.first_overlap(Rect(rect.x, rect.y - gap, rect.w, rect.h + 2 * gap))
            if hit is not None:
                down = max(down, self.rect(hit).bottom + ROOT_GAP - rect.top)
        return down

    def _lay_row(
        self, ids: list[str], x: float = 0.0, y: float = 0.0, apart: bool = False
    ) -> None:
        """``apart`` adds room for the boundary lines that separate two."""
        previous: str | None = None
        for id in ids:
            if previous is not None:
                x += ROW_GAP + (self._nesting.room_between(previous, id) if apart else 0.0)
            if id in self._nodes:
                self._resolved[(id, Axis.X)] = x
                self._resolved[(id, Axis.Y)] = y
                x += self._nodes[id].size.w
            else:
                size = self._empty_sizes[id]
                self.empty[id] = Rect(x, y, size.w, size.h)
                x += size.w
            previous = id

    def rect(self, id: str) -> Rect:
        node = self._nodes[id]
        return Rect(self.coord(id, Axis.X), self.coord(id, Axis.Y), node.size.w, node.size.h)

    def coord(self, id: str, axis: Axis) -> float:
        """Without recursion, so long chains fit."""
        pending = [(id, axis)]
        expanded: set[tuple[str, Axis]] = set()
        while pending:
            key = pending[-1]
            if key in self._resolved:
                pending.pop()
                continue
            constraint = _effective(self._nodes[key[0]], key[1])
            target = getattr(constraint, "target", None)
            deps = ((target, Axis.X), (target, Axis.Y)) if target else ()
            missing = [k for k in deps if k not in self._resolved]
            if missing:
                if key in expanded:
                    raise ValueError(f"placement cycle through '{key[0]}'")
                expanded.add(key)
                pending.extend(missing)
                continue
            self._resolved[key] = self._solve(self._nodes[key[0]], key[1])
            pending.pop()
        return self._resolved[(id, axis)]

    def _solve(self, node: LayoutNode, axis: Axis) -> float:
        constraint = _effective(node, axis)
        size = node.size.w if axis is Axis.X else node.size.h
        if constraint is None:
            return 0.0
        if isinstance(constraint, DirectionalConstraint):
            target = self.rect(constraint.target)
            d, gap = constraint.direction, constraint.gap
            if d is Direction.RIGHT_OF:
                return target.right + gap
            if d is Direction.LEFT_OF:
                return target.left - gap - size
            if d is Direction.BELOW:
                return target.bottom + gap
            return target.top - gap - size
        target = self.rect(constraint.target)
        return {
            Alignment.LEFT: target.left,
            Alignment.RIGHT: target.right - size,
            Alignment.CENTER: target.center.x - size / 2,
            Alignment.TOP: target.top,
            Alignment.BOTTOM: target.bottom - size,
            Alignment.MIDDLE: target.top + _middle(self._nodes[constraint.target]) - _middle(node),
        }[constraint.alignment]


def grown_together(
    problem: LayoutProblem, extra: dict[tuple[str, Axis], float]
) -> dict[tuple[str, Axis], float]:
    """``extra`` is by how much gaps that grow do. The boxes whose gaps cross the same boundary
    in the same direction share the most of it, since its line only moves when they all do."""
    nesting = _Nesting(problem)
    shared: dict[tuple[str, Direction], list[tuple[str, Axis]]] = {}
    grown = dict(extra)
    most: dict[tuple[str, Direction], float] = {}
    for node in problem.nodes:
        for gap in (node.x, node.y):
            if not isinstance(gap, DirectionalConstraint) or not gap.grows:
                continue
            boundary, _ = nesting.apart(node.id, gap.target)
            if boundary == node.id:
                continue
            key, group = (node.id, gap.axis), (boundary, gap.direction)
            shared.setdefault(group, []).append(key)
            most[group] = max(most.get(group, 0.0), extra.get(key, 0.0))
    for group, by in most.items():
        if by:
            grown.update((key, by) for key in shared[group])
    return grown


class PlacementSolver:
    def solve(self, problem: LayoutProblem) -> Placements:
        """Raises ``NodeOverlap``, ``BoundaryOverlap`` or ``BoundariesOverlap``."""
        try:
            return self._solve(problem)
        except LayoutError as error:
            error.short_gap = any(
                id == error.at and not constraint.grows for id, constraint, _ in _crowded(problem)
            )
            raise

    def drawable(self, problem: LayoutProblem) -> LayoutProblem:
        """``problem`` with its boundaries cleared and room for the lines that the gaps which are
        not written cross. If its boxes do not fit, what is inside the innermost boundary comes
        last in the row, those gaps are tighter, or the unplaced boxes go below the placed
        ones."""
        if not any(n.x or n.y for n in problem.nodes):
            return self._clear_boundaries(problem)
        later = _innermost_last(problem) if problem.grouped else problem
        below = replace(later, beside=None) if problem.grouped else problem
        orders = (_roomy(problem), _roomy(later), problem, later)
        for other in dict.fromkeys((*orders, _tight(problem), _tight(later), below, _tight(below))):
            candidate = self._clear_boundaries(other)
            if self._fits(candidate):
                return self.levelled(candidate)
        return self._clear_boundaries(below)

    def levelled(self, problem: LayoutProblem) -> LayoutProblem:
        """With the gaps that are not written large enough that what is below, or above, the
        boxes of one row is a row too, if everything still fits."""
        level = problem
        for _ in range(MAX_CLEARINGS):
            wider = _with_level_rows(level)
            if wider == level:
                break
            level = wider
        return level if level == problem or self._fits(level) else problem

    def _fits(self, problem: LayoutProblem) -> bool:
        try:
            self._solve(problem)
        except LayoutError:
            return False
        return True

    def _clear_boundaries(self, problem: LayoutProblem) -> LayoutProblem:
        """With each growing gap large enough that no boundary around only one of its two boxes
        reaches the other, or the same problem when that takes more than larger gaps."""
        clear = problem
        for _ in range(MAX_CLEARINGS):
            nodes = {n.id: n for n in clear.nodes}
            grown = False
            for id, constraint, by in _crowded(clear):
                if constraint.grows:
                    wider = replace(constraint, gap=constraint.gap + by)
                    nodes[id] = replace(nodes[id], **{constraint.axis.value: wider})
                    grown = True
            if not grown:
                return clear
            clear = replace(clear, nodes=tuple(nodes.values()))
        return problem

    def _solve(self, problem: LayoutProblem) -> Placements:
        nesting = _Nesting(problem)
        solver = _Solver(problem, nesting)
        placed = {n.id: n for n in problem.nodes}
        nodes = {n.id: solver.rect(n.id) for n in problem.nodes}
        grid = Grid()
        for later, rect in nodes.items():
            earlier = grid.first_overlap(rect)
            if earlier is not None:
                n, e = placed[later], placed[earlier]
                at = earlier if not (n.x or n.y) and (e.x or e.y) else later
                raise NodeOverlap(later, earlier, at)
            grid.add(later, rect)
        boundaries = nesting.enclose({**nodes, **solver.empty})

        def moved(boundary: str, area: Rect) -> str | None:
            """The first placed member that reaches into ``area`` with the padding around it."""
            outside = len(nesting.around(boundary))
            for m in nesting.members(boundary):
                n = placed[m]
                levels = len(nesting.around(m)) - outside
                if (n.x or n.y) and overlaps(_enclose([nesting.held(m, nodes[m])], levels), area):
                    return m
            return None

        by_id = {b.id: b for b in problem.boundaries}
        areas = Grid()
        for boundary in sorted(problem.boundaries, key=lambda b: len(nesting.around(b.id))):
            area = boundaries[boundary.id]
            id = grid.first_overlap(area, skip=set(nesting.members(boundary.id)))
            if id is not None:
                n = placed[id]
                new = solver.grown_by(boundary.id, nodes[id])
                at = new or (id if n.x or n.y else moved(boundary.id, nodes[id]))
                raise BoundaryOverlap(id, boundary.id, boundary.kind, at, grown_by=new)
            earlier = areas.first_overlap(area, skip=nesting.around(boundary.id))
            if earlier is not None:
                other = boundaries[earlier]
                at = (
                    solver.grown_by(boundary.id, other)
                    or solver.grown_by(earlier, area)
                    or moved(boundary.id, other)
                    or moved(earlier, area)
                )
                raise BoundariesOverlap(
                    boundary.id, boundary.kind, earlier, by_id[earlier].kind, at
                )
            areas.add(boundary.id, area)
        return Placements(nodes=nodes, boundaries=boundaries)

    def spread(
        self, problem: LayoutProblem, placements: Placements, pushes: Sequence[Push]
    ) -> Placements:
        """What a push moves stays in place relative to each other, so no two boxes come closer."""

        def moved(rect: Rect) -> Rect:
            dx = sum(p.by for p in pushes if p.axis is Axis.X and rect.left >= p.at)
            dy = sum(p.by for p in pushes if p.axis is Axis.Y and rect.top >= p.at)
            return Rect(rect.x + dx, rect.y + dy, rect.w, rect.h)

        nesting = _Nesting(problem)
        nodes = {id: moved(rect) for id, rect in placements.nodes.items()}
        empty = {b.id: moved(placements.boundaries[b.id]) for b in nesting.empty}
        return Placements(nodes=nodes, boundaries=nesting.enclose({**nodes, **empty}))


def _innermost_last(problem: LayoutProblem) -> LayoutProblem:
    nesting = _Nesting(problem)
    people = problem.beside or ()
    outside = len(problem.boundaries) + 1

    def depth(node: LayoutNode) -> int:
        return 0 if node.id in people else len(nesting.around(node.id)) or outside

    return replace(problem, nodes=tuple(sorted(problem.nodes, key=depth)))


def _with_level_rows(problem: LayoutProblem) -> LayoutProblem:
    hanging = [
        (n, n.y)
        for n in problem.nodes
        if n.column is None and n.x is None and isinstance(n.y, DirectionalConstraint) and n.y.grows
    ]
    if len(hanging) < 2:
        return problem
    nesting = _Nesting(problem)
    solver = _Solver(problem, nesting)
    nodes = {n.id: n for n in problem.nodes}

    def level(id: str) -> float:
        return solver.rect(id).top + _middle(nodes[id])

    rows: list[list[tuple[LayoutNode, DirectionalConstraint]]] = []
    last: tuple[str, int, float] | None = None
    for key, node, gap in sorted(
        (
            ((gap.direction.value, nesting.lines_between(node.id, gap.target), level(gap.target)), node, gap)
            for node, gap in hanging
        ),
        key=lambda h: h[0],
    ):
        if last is None or key[:2] != last[:2] or key[2] - last[2] > 1:
            rows.append([])
        rows[-1].append((node, gap))
        last = key
    for row in rows:
        way = 1 if row[0][1].direction is Direction.BELOW else -1
        furthest = max(way * level(node.id) for node, _ in row)
        for node, gap in row:
            by = furthest - way * level(node.id)
            if by > 0.01:
                nodes[node.id] = replace(node, y=replace(gap, gap=gap.gap + by))
    return replace(problem, nodes=tuple(nodes.values()))


def _with_growing(
    problem: LayoutProblem, gap: Callable[[LayoutNode, DirectionalConstraint], float]
) -> LayoutProblem:
    def changed(node: LayoutNode) -> LayoutNode:
        gaps = {
            c.axis.value: replace(c, gap=gap(node, c))
            for c in (node.x, node.y)
            if isinstance(c, DirectionalConstraint) and c.grows
        }
        return replace(node, **gaps) if gaps else node

    return replace(problem, nodes=tuple(changed(n) for n in problem.nodes))


def _roomy(problem: LayoutProblem) -> LayoutProblem:
    """As between two boxes of the row, a gap is measured from the boundary lines in it."""
    nesting = _Nesting(problem)

    def roomy(node: LayoutNode, gap: DirectionalConstraint) -> float:
        if gap.axis is Axis.X:
            return gap.gap + nesting.room_between(node.id, gap.target)
        return gap.gap + BOUNDARY_PADDING * nesting.lines_between(node.id, gap.target)

    return _with_growing(problem, roomy)


def _tight(problem: LayoutProblem) -> LayoutProblem:
    return _with_growing(
        problem, lambda _, c: min(c.gap, TIGHT_GAP) if c.axis is Axis.X else c.gap
    )


def _crowded(problem: LayoutProblem) -> Iterator[tuple[str, DirectionalConstraint, float]]:
    """Each node whose gap leaves it, or a boundary around it, on a boundary around its target
    or the other way round, and what the gap lacks. Of a node's two gaps, one that grows,
    and then the one that lacks least."""
    if not problem.boundaries:
        return
    nesting = _Nesting(problem)
    solver = _Solver(problem, nesting)
    rects = {n.id: solver.rect(n.id) for n in problem.nodes}
    areas = {**rects, **nesting.enclose({**rects, **solver.empty})}
    for node in problem.nodes:
        short = []
        for constraint in (node.x, node.y):
            if not isinstance(constraint, DirectionalConstraint):
                continue
            own, other = nesting.apart(node.id, constraint.target)
            if (own, other) == (node.id, constraint.target):
                continue
            if overlaps(areas[own], areas[other]):
                room = _room(constraint.direction, areas[own], areas[other])
                short.append((ROOT_GAP - room, constraint))
        if short:
            by, constraint = min(short, key=lambda s: (not s[1].grows, s[0]))
            yield node.id, constraint, by


def _room(direction: Direction, rect: Rect, other: Rect) -> float:
    """From ``other`` to ``rect``, which lies in ``direction`` of it; negative when they overlap."""
    return {
        Direction.RIGHT_OF: rect.left - other.right,
        Direction.LEFT_OF: other.left - rect.right,
        Direction.BELOW: rect.top - other.bottom,
        Direction.ABOVE: other.top - rect.bottom,
    }[direction]


def _grown(rect: Rect, dx: float, dy: float) -> Rect:
    return Rect(rect.x - dx, rect.y - dy, rect.w + 2 * dx, rect.h + 2 * dy)


def _enclose(rects: list[Rect], levels: int = 1) -> Rect:
    padding = levels * BOUNDARY_PADDING
    left = min(r.left for r in rects) - padding
    top = min(r.top for r in rects) - padding
    right = max(r.right for r in rects) + padding
    bottom = max(r.bottom for r in rects) + padding
    return Rect(left, top, right - left, bottom - top)
