from __future__ import annotations

import math
from collections.abc import Collection, Iterable, Iterator, Sequence

from vellum.domain.layout.geometry import Point, Rect


def overlaps(r: Rect, s: Rect) -> bool:
    # The fields, not left and right: routing asks this millions of times.
    return r.x < s.x + s.w and s.x < r.x + r.w and r.y < s.y + s.h and s.y < r.y + r.h


def crosses(p: Point, q: Point, rect: Rect) -> bool:
    """Assumes that ``p``-``q`` is axis-aligned."""
    return (
        min(p.x, q.x) < rect.x + rect.w
        and max(p.x, q.x) > rect.x
        and min(p.y, q.y) < rect.y + rect.h
        and max(p.y, q.y) > rect.y
    )


class Grid:
    """Rects bucketed into square cells, so an overlap query looks only at those near it."""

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
        """The earliest added one."""
        for i in self._near(self._cells_of(rect)):
            id, other = self._items[i]
            if id not in skip and overlaps(rect, other):
                return id
        return None

    def overlapping(self, rect: Rect) -> Iterator[tuple[str, Rect]]:
        for i in self._near(self._cells_of(rect)):
            if overlaps(rect, self._items[i][1]):
                yield self._items[i]

    def hits(self, rect: Rect, margin: float = 0.0) -> bool:
        """``margin`` widens ``rect`` on every side."""
        return self._hits(rect, margin, None)

    def hits_other(self, rect: Rect, id: str, margin: float = 0.0) -> bool:
        """Something added under another id."""
        return self._hits(rect, margin, id)

    def _hits(self, rect: Rect, margin: float, own: str | None) -> bool:
        # overlaps() and grown() inlined: a drawing with many arrows asks this 100,000 times.
        left, top = rect.x - margin, rect.y - margin
        right, bottom = left + (rect.w + 2 * margin), top + (rect.h + 2 * margin)
        items = self._items
        for i in self._along(left, top, right, bottom):
            id, other = items[i]
            if (
                left < other.x + other.w
                and other.x < right
                and top < other.y + other.h
                and other.y < bottom
                and id != own
            ):
                return True
        return False

    def crossed(self, points: Sequence[Point]) -> list[str]:
        return [self._items[i][0] for i in sorted(set(self._crossings(points)))]

    def is_crossed(self, points: Sequence[Point]) -> bool:
        return any(True for _ in self._crossings(points))

    def _crossings(self, points: Sequence[Point]) -> Iterator[int]:
        """One index can come more than once."""
        for p, q in zip(points, points[1:]):
            left, right = min(p.x, q.x), max(p.x, q.x)
            top, bottom = min(p.y, q.y), max(p.y, q.y)
            for i in self._along(left, top, right, bottom):
                rect = self._items[i][1]
                # crosses() inlined: routing asks this millions of times.
                if (
                    left < rect.x + rect.w
                    and right > rect.x
                    and top < rect.y + rect.h
                    and bottom > rect.y
                ):
                    yield i

    def _along(self, left: float, top: float, right: float, bottom: float) -> Iterator[int]:
        x0, x1 = math.floor(left / self.CELL), math.floor(right / self.CELL)
        y0, y1 = math.floor(top / self.CELL), math.floor(bottom / self.CELL)
        # A box can be placed so far away that the cells outnumber the boxes.
        if (x1 - x0 + 1) * (y1 - y0 + 1) > max(self.MAX_CELLS, len(self._items)):
            yield from range(len(self._items))
            return
        yield from self._big
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                yield from self._cells.get((x, y), ())

    def _near(self, cells: list[tuple[int, int]] | None) -> Iterable[int]:
        """In the order added."""
        if cells is None:
            return range(len(self._items))
        return sorted({i for c in cells for i in self._cells.get(c, ())}.union(self._big))
