"""``View``: an entity inside the ``C4Model`` aggregate. Only the root changes it."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Mapping
from dataclasses import replace
from types import MappingProxyType

from vellum.domain.model.errors import (
    AlreadyHidden,
    ConflictingPlacement,
    ConflictingSides,
    PlacementCycle,
    SelfPlacement,
)
from vellum.domain.model.values import (
    Aligned,
    ArrowSides,
    AxisPlacement,
    Directional,
    ElementId,
    Placement,
    ViewId,
)


class View:
    """``id`` is None for the implicit view of a file that writes none."""

    def __init__(self, id: ViewId | None) -> None:
        self.id = id
        self._placements: dict[ElementId, Placement] = {}
        self._placed_against: dict[ElementId, list[ElementId]] = {}
        self._hidden: set[ElementId] = set()
        self._sides: dict[tuple[ElementId, ElementId], ArrowSides] = {}

    @property
    def placements(self) -> Mapping[ElementId, Placement]:
        return MappingProxyType(self._placements)

    @property
    def hidden(self) -> frozenset[ElementId]:
        return frozenset(self._hidden)

    @property
    def sides(self) -> Mapping[tuple[ElementId, ElementId], ArrowSides]:
        """The sides of the arrows from one element to another, by (source, target)."""
        return MappingProxyType(self._sides)

    def placement_of(self, id: ElementId) -> Placement:
        return self._placements.get(id, Placement())

    def _place(self, element: ElementId, placement: AxisPlacement) -> None:
        target = target_of(placement)
        if target is not None:
            if target == element:
                raise SelfPlacement(element)
            path = self._placement_path(target, element)
            if path is not None:
                raise PlacementCycle((element, *path))
        current = self.placement_of(element)
        if getattr(current, placement.axis.value) is not None:
            raise ConflictingPlacement(element, placement.axis)
        self._placements[element] = replace(current, **{placement.axis.value: placement})
        if target is not None:
            self._placed_against.setdefault(target, []).append(element)

    def _hide(self, element: ElementId) -> None:
        if element in self._hidden:
            raise AlreadyHidden(element)
        self._hidden.add(element)

    def _route_sides(self, source: ElementId, target: ElementId, sides: ArrowSides) -> None:
        if (source, target) in self._sides:
            raise ConflictingSides(source, target)
        self._sides[(source, target)] = sides

    def _placement_path(
        self, start: ElementId, goal: ElementId
    ) -> tuple[ElementId, ...] | None:
        """A path from ``start`` to ``goal`` following placement targets, if any.

        Searches forwards from ``start`` and backwards from ``goal`` in turn and
        stops when either side runs out, so a long chain costs only as much as
        its shorter side."""
        if start == goal:
            return (start,)
        forward: dict[ElementId, ElementId | None] = {start: None}
        backward: dict[ElementId, ElementId | None] = {goal: None}
        ahead, behind = deque([start]), deque([goal])
        while ahead and behind:
            meet = self._expand(ahead, forward, backward, self._targets_of)
            if meet is None:
                meet = self._expand(behind, backward, forward, self._placed_against_of)
            if meet is not None:
                head: list[ElementId] = []
                node: ElementId | None = meet
                while node is not None:
                    head.append(node)
                    node = forward[node]
                tail: list[ElementId] = []
                node = backward[meet]
                while node is not None:
                    tail.append(node)
                    node = backward[node]
                return (*reversed(head), *tail)
        return None

    @staticmethod
    def _expand(
        queue: deque[ElementId],
        seen: dict[ElementId, ElementId | None],
        other: dict[ElementId, ElementId | None],
        step: Callable[[ElementId], Iterable[ElementId]],
    ) -> ElementId | None:
        """Visit the next element of ``queue``; returns where it meets ``other``."""
        current = queue.popleft()
        for nxt in step(current):
            if nxt in seen:
                continue
            seen[nxt] = current
            if nxt in other:
                return nxt
            queue.append(nxt)
        return None

    def _targets_of(self, id: ElementId) -> list[ElementId]:
        placement = self.placement_of(id)
        return [
            t
            for t in (target_of(p) for p in (placement.x, placement.y) if p is not None)
            if t is not None
        ]

    def _placed_against_of(self, id: ElementId) -> list[ElementId]:
        return self._placed_against.get(id, [])


def target_of(placement: AxisPlacement) -> ElementId | None:
    if isinstance(placement, (Directional, Aligned)):
        return placement.target
    return None
