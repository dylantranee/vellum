"""The ``C4Model`` aggregate root.

Invariants (enforced here, tested at this seam):
- ids are unique
- relationship and boundary references exist; no element relates to itself
- each container belongs to at most one system
- themes are valid
- each element has at most one constraint per axis
- placement has no cycles
"""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Callable, Iterable
from dataclasses import replace

from vellum.domain.model.entities import (
    Container,
    Element,
    Person,
    Relationship,
    SoftwareSystem,
)
from vellum.domain.model.errors import (
    ConflictingPlacement,
    DuplicateElement,
    InvalidColor,
    PlacementCycle,
    SelfPlacement,
    SelfRelationship,
    SystemReference,
    UnknownElement,
    UnknownTheme,
)
from vellum.domain.model.values import (
    Aligned,
    AxisPlacement,
    Color,
    ContainerShape,
    Description,
    Directional,
    ElementId,
    ElementKind,
    Name,
    Placement,
    Side,
    Technology,
    Theme,
)


_HEX_COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")


class C4Model:
    def __init__(self) -> None:
        self._persons: dict[ElementId, Person] = {}
        self._systems: dict[ElementId, SoftwareSystem] = {}
        self._containers: dict[ElementId, Container] = {}
        self._relationships: list[Relationship] = []
        self._themes: dict[ElementKind, Theme] = {}
        self._placements: dict[ElementId, Placement] = {}
        self._placed_against: dict[ElementId, list[ElementId]] = {}

    def add_person(
        self,
        id: ElementId,
        name: Name,
        description: Description | None = None,
        color: Color | None = None,
    ) -> Person:
        self._ensure_new(id)
        _ensure_color(color)
        person = Person(id, name, description, color)
        self._persons[id] = person
        return person

    def add_system(
        self,
        id: ElementId,
        name: Name,
        description: Description | None = None,
        color: Color | None = None,
    ) -> SoftwareSystem:
        self._ensure_new(id)
        _ensure_color(color)
        system = SoftwareSystem(id, name, description, color)
        self._systems[id] = system
        return system

    def add_container(
        self,
        id: ElementId,
        name: Name,
        *,
        system: ElementId | None = None,
        technology: Technology | None = None,
        description: Description | None = None,
        shape: ContainerShape = ContainerShape.BOX,
        color: Color | None = None,
    ) -> Container:
        self._ensure_new(id)
        if system is not None and system not in self._systems:
            raise UnknownElement(system, referenced_by=id)
        _ensure_color(color)
        container = Container(id, name, system, technology, description, shape, color)
        self._containers[id] = container
        return container

    def relate(
        self,
        source: ElementId,
        target: ElementId,
        description: Description,
        technology: Technology | None = None,
        from_side: Side | None = None,
        to_side: Side | None = None,
    ) -> Relationship:
        self._ensure_node(source, referenced_by=target, use="relate from")
        self._ensure_node(target, referenced_by=source, use="relate to")
        if source == target:
            raise SelfRelationship(source)
        relationship = Relationship(source, target, description, technology, from_side, to_side)
        self._relationships.append(relationship)
        return relationship

    def define_theme(self, kind: str, color: Color) -> Theme:
        """Raises ``UnknownTheme`` if ``kind`` is not an element kind."""
        if kind not in {k.value for k in ElementKind}:
            raise UnknownTheme(kind)
        _ensure_color(color)
        theme = Theme(ElementKind(kind), color)
        self._themes[theme.kind] = theme
        return theme

    def place(self, element: ElementId, placement: AxisPlacement) -> None:
        """Add one axis constraint (the axis is implied by ``placement``)."""
        self.element(element)
        target = _target_of(placement)
        if target is not None:
            self._ensure_node(target, referenced_by=element, use="place against")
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

    def _ensure_new(self, id: ElementId) -> None:
        if id in self._persons or id in self._systems or id in self._containers:
            raise DuplicateElement(id)

    def _ensure_declared(self, id: ElementId, referenced_by: ElementId) -> None:
        if not self._is_declared(id):
            raise UnknownElement(id, referenced_by=referenced_by)

    def _ensure_node(self, id: ElementId, referenced_by: ElementId, use: str) -> None:
        """``id`` is a declared person or container (a system is a boundary)."""
        self._ensure_declared(id, referenced_by)
        if id in self._systems:
            has_containers = any(c.system == id for c in self._containers.values())
            raise SystemReference(id, referenced_by, use, has_containers)

    def _is_declared(self, id: ElementId) -> bool:
        return id in self._persons or id in self._systems or id in self._containers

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
            for t in (_target_of(p) for p in (placement.x, placement.y) if p is not None)
            if t is not None
        ]

    def _placed_against_of(self, id: ElementId) -> list[ElementId]:
        return self._placed_against.get(id, [])

    @property
    def persons(self) -> tuple[Person, ...]:
        return tuple(self._persons.values())

    @property
    def systems(self) -> tuple[SoftwareSystem, ...]:
        return tuple(self._systems.values())

    @property
    def containers(self) -> tuple[Container, ...]:
        return tuple(self._containers.values())

    @property
    def relationships(self) -> tuple[Relationship, ...]:
        return tuple(self._relationships)

    @property
    def themes(self) -> dict[ElementKind, Theme]:
        return dict(self._themes)

    def element(self, id: ElementId) -> Element:
        """Raises ``UnknownElement`` if ``id`` is not declared."""
        for elements in (self._persons, self._systems, self._containers):
            if id in elements:
                return elements[id]
        raise UnknownElement(id)

    def placement_of(self, id: ElementId) -> Placement:
        return self._placements.get(id, Placement())

    def color_of(self, id: ElementId) -> Color | None:
        """Inline color, else the theme color for the element's kind, else None."""
        element = self.element(id)
        if element.color is not None:
            return element.color
        theme = self._themes.get(_kind_of(element))
        return theme.color if theme is not None else None


def _ensure_color(color: Color | None) -> None:
    if color is not None and not _HEX_COLOR.fullmatch(color.value):
        raise InvalidColor(color)


def _kind_of(element: Element) -> ElementKind:
    if isinstance(element, Person):
        return ElementKind.PERSON
    if isinstance(element, SoftwareSystem):
        return ElementKind.SYSTEM
    return ElementKind.CONTAINER


def _target_of(placement: AxisPlacement) -> ElementId | None:
    if isinstance(placement, (Directional, Aligned)):
        return placement.target
    return None
