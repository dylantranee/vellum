"""Overlap queries over many rects."""

from __future__ import annotations

import math
from collections.abc import Collection, Iterable

from vellum.domain.layout.geometry import Rect


def overlaps(r: Rect, s: Rect) -> bool:
    return r.left < s.right and s.left < r.right and r.top < s.bottom and s.top < r.bottom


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
        x0, x1 = math.floor(rect.left / self.CELL), math.floor(rect.right / self.CELL)
        y0, y1 = math.floor(rect.top / self.CELL), math.floor(rect.bottom / self.CELL)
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
        cells = self._cells_of(rect)
        candidates: Iterable[int]
        if cells is None:
            candidates = range(len(self._items))
        else:
            near = {i for c in cells for i in self._cells.get(c, ())}
            candidates = sorted(near.union(self._big))
        for i in candidates:
            id, other = self._items[i]
            if id not in skip and overlaps(rect, other):
                return id
        return None
