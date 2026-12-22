"""The ``C4Model`` aggregate root.

Invariants (enforced here, tested at this seam):
- ids are unique
- relationship and boundary references exist; no element relates to itself
- each container belongs to at most one system, each component to one container
- no relationship joins an element and one that contains it
- themes are valid
- each element has at most one constraint per axis
- placement has no cycles
"""

from __future__ import annotations

import re

from vellum.domain.model.entities import (
    Component,
    Container,
    Element,
    Person,
    Relationship,
    SoftwareSystem,
)
from vellum.domain.model.errors import (
    ContainedRelationship,
    DuplicateElement,
    InvalidColor,
    NotInView,
    SelfRelationship,
    SystemReference,
    UnknownElement,
    UnknownTheme,
)
from vellum.domain.model.projection import Projection, ShownArrow, ShownBoundary, ShownBox
from vellum.domain.model.values import (
    AxisPlacement,
    Color,
    ContainerShape,
    Description,
    ElementId,
    ElementKind,
    Name,
    Placement,
    Side,
    Technology,
    Theme,
    ViewId,
)
from vellum.domain.model.view import View, target_of


_HEX_COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")


class C4Model:
    def __init__(self) -> None:
        self._persons: dict[ElementId, Person] = {}
        self._systems: dict[ElementId, SoftwareSystem] = {}
        self._containers: dict[ElementId, Container] = {}
        self._components: dict[ElementId, Component] = {}
        self._relationships: list[Relationship] = []
        self._themes: dict[ElementKind, Theme] = {}
        self._implicit = View(None)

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

    def add_component(
        self,
        id: ElementId,
        name: Name,
        *,
        container: ElementId,
        technology: Technology | None = None,
        description: Description | None = None,
        color: Color | None = None,
    ) -> Component:
        self._ensure_new(id)
        if container not in self._containers:
            raise UnknownElement(container, referenced_by=id)
        _ensure_color(color)
        component = Component(id, name, container, technology, description, color)
        self._components[id] = component
        return component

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
        for outer, inner in ((source, target), (target, source)):
            if outer in self._ancestors(inner):
                raise ContainedRelationship(source, target, outer)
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
        view = self._implicit
        self.element(element)
        target = target_of(placement)
        if target is not None:
            self._ensure_node(target, referenced_by=element, use="place against")
        for id in (element, target):
            if id in self._components:
                raise NotInView(id, None)
        view._place(element, placement)

    def _ensure_new(self, id: ElementId) -> None:
        if self._is_declared(id):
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
        return any(id in elements for elements in self._elements)

    @property
    def _elements(self) -> tuple[dict[ElementId, Element], ...]:
        return self._persons, self._systems, self._containers, self._components

    def _ancestors(self, id: ElementId) -> tuple[ElementId, ...]:
        """The elements that contain ``id``, innermost first."""
        element = self.element(id)
        if isinstance(element, Component):
            return (element.container, *self._ancestors(element.container))
        if isinstance(element, Container) and element.system is not None:
            return (element.system,)
        return ()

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
    def components(self) -> tuple[Component, ...]:
        return tuple(self._components.values())

    @property
    def relationships(self) -> tuple[Relationship, ...]:
        return tuple(self._relationships)

    @property
    def themes(self) -> dict[ElementKind, Theme]:
        return dict(self._themes)

    def element(self, id: ElementId) -> Element:
        """Raises ``UnknownElement`` if ``id`` is not declared."""
        for elements in self._elements:
            if id in elements:
                return elements[id]
        raise UnknownElement(id)

    def placement_of(self, id: ElementId) -> Placement:
        return self._implicit.placement_of(id)

    @property
    def views(self) -> tuple[View, ...]:
        """The one implicit view, which has no identity, when none is written."""
        return (self._implicit,)

    def project(self, view: ViewId | None = None) -> Projection:
        """What ``view`` shows; None is the implicit view."""
        if view is not None:
            raise NotImplementedError(f"view {view} is not projected yet")
        if self._components:
            raise NotImplementedError("components are not projected yet")
        members: dict[ElementId, list[ElementId]] = {id: [] for id in self._systems}
        for container in self._containers.values():
            if container.system is not None:
                members[container.system].append(container.id)
        return Projection(
            view=None,
            boxes=tuple(
                ShownBox(element, self._implicit.placement_of(element.id), self.color_of(element.id))
                for element in (*self._persons.values(), *self._containers.values())
            ),
            boundaries=tuple(
                ShownBoundary(system, tuple(members[system.id]), color=self.color_of(system.id))
                for system in self._systems.values()
            ),
            arrows=tuple(
                ShownArrow(
                    index, r.source, r.target, r.description, r.technology, r.from_side, r.to_side
                )
                for index, r in enumerate(self._relationships)
            ),
        )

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
    if isinstance(element, Container):
        return ElementKind.CONTAINER
    return ElementKind.COMPONENT

