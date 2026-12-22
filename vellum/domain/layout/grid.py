"""Overlap queries over many rects."""

from __future__ import annotations

import math
from collections.abc import Collection, Iterable, Sequence

from vellum.domain.layout.geometry import Point, Rect


def overlaps(r: Rect, s: Rect) -> bool:
    # The fields, not left and right: routing asks this millions of times.
    return r.x < s.x + s.w and s.x < r.x + r.w and r.y < s.y + s.h and s.y < r.y + r.h


def crosses(p: Point, q: Point, rect: Rect) -> bool:
    """Whether the axis-aligned segment ``p``-``q`` enters ``rect``'s interior."""
    return (
        min(p.x, q.x) < rect.x + rect.w
        and max(p.x, q.x) > rect.x
        and min(p.y, q.y) < rect.y + rect.h
        and max(p.y, q.y) > rect.y
    )


class Grid:
    """Rects bucketed into square cells, so an overlap query looks only at the
    rects near it. A rect spanning more than ``MAX_CELLS`` cells is checked by
    every query instead, and such a query checks every rect."""

    CELL = 256.0
    MAX_CELLS = 64

    def __init__(self) -> None:
        self._cells: dict[tuple[int, int], list[int]] = {}
        self._items: list[tuple[str, Rect]] = []
        self._big: list[int] = []

    def _cells_of(self, rect: Rect) -> list[tuple[int, int]] | None:
        return self._cells_between(rect.left, rect.top, rect.right, rect.bottom)

    def _cells_between(
        self, left: float, top: float, right: float, bottom: float
    ) -> list[tuple[int, int]] | None:
        x0, x1 = math.floor(left / self.CELL), math.floor(right / self.CELL)
        y0, y1 = math.floor(top / self.CELL), math.floor(bottom / self.CELL)
        if (x1 - x0 + 1) * (y1 - y0 + 1) > self.MAX_CELLS:
            return None
        return [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]

    def add(self, id: str, rect: Rect) -> None:
        index = len(self._items)
        self._items.append((id, rect))
        cells = self._cells_of(rect)
        if cells is None:
            self._big.append(index)
            return
        for cell in cells:
            self._cells.setdefault(cell, []).append(index)

    def first_overlap(self, rect: Rect, skip: Collection[str] = ()) -> str | None:
        """The earliest added rect that overlaps ``rect``, ids in ``skip`` aside."""
        for i in self._near(self._cells_of(rect)):
            id, other = self._items[i]
            if id not in skip and overlaps(rect, other):
                return id
        return None

    def hits(self, rect: Rect) -> bool:
        """Whether any added rect overlaps ``rect``."""
        cells = self._cells_of(rect)
        if cells is None:
            return any(overlaps(rect, other) for _, other in self._items)
        near = (i for indices in (*(self._cells.get(c, ()) for c in cells), self._big) for i in indices)
        return any(overlaps(rect, self._items[i][1]) for i in near)

    def crossed(self, points: Sequence[Point]) -> list[str]:
        """The added rects that the path through ``points`` enters, in the order added."""
        found = set()
        for p, q in zip(points, points[1:]):
            cells = self._cells_between(min(p.x, q.x), min(p.y, q.y), max(p.x, q.x), max(p.y, q.y))
            found.update(i for i in self._near(cells) if crosses(p, q, self._items[i][1]))
        return [self._items[i][0] for i in sorted(found)]

    def _near(self, cells: list[tuple[int, int]] | None) -> Iterable[int]:
        """The rects that may reach into ``cells``, in the order added."""
        if cells is None:
            return range(len(self._items))
        return sorted({i for c in cells for i in self._cells.get(c, ())}.union(self._big))
