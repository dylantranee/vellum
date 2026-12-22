"""The ``C4Model`` aggregate root.

Invariants (enforced here, tested at this seam):
- ids are unique
- relationship and boundary references exist; no element relates to itself
- each container belongs to at most one system, each component to one container
- group names are unique, and each person and system is in at most one group
- no relationship joins an element and one that contains it
- themes are valid
- each view's kind and scope are unique, and the scope is of the kind it takes
- within a view, each element has at most one constraint per axis, placement has
  no cycles, and the scope is not hidden
- the lines of a projected view name only what it draws (``check_view``)
- once the model has views, placement and arrow sides are inside them
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterator
from contextlib import contextmanager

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
    DuplicateGroup,
    DuplicateView,
    HiddenScope,
    InvalidColor,
    MissingSides,
    ModelError,
    NoSuchArrow,
    NotInView,
    OutsideView,
    SelfRelationship,
    SystemReference,
    TooManyViews,
    UnknownElement,
    UnknownGroup,
    UnknownTheme,
    UnknownView,
    UnknownViewKind,
    WrongScope,
)
from vellum.domain.model.projection import Projection
from vellum.domain.model.projector import Projector
from vellum.domain.model.values import (
    ArrowSides,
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
    ViewKind,
)
from vellum.domain.model.view import View, target_of


_HEX_COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")

MAX_VIEWS = 50


class C4Model:
    def __init__(self) -> None:
        self._groups: dict[Name, None] = {}
        self._persons: dict[ElementId, Person] = {}
        self._systems: dict[ElementId, SoftwareSystem] = {}
        self._containers: dict[ElementId, Container] = {}
        self._components: dict[ElementId, Component] = {}
        self._relationships: list[Relationship] = []
        self._themes: dict[ElementKind, Theme] = {}
        self._implicit: View | None = View(None)
        self._views: dict[ViewId, View] = {}
        self._projectors: dict[ViewId | None, Projector] = {}
        self._turns: dict[ElementId, int] | None = None

    def add_group(self, name: Name) -> None:
        """Declare a group that people and systems can be added to."""
        if name in self._groups:
            raise DuplicateGroup(name)
        self._groups[name] = None

    def add_person(
        self,
        id: ElementId,
        name: Name,
        description: Description | None = None,
        color: Color | None = None,
        group: Name | None = None,
    ) -> Person:
        self._ensure_new(id)
        self._ensure_group(group)
        _ensure_color(color)
        person = Person(id, name, description, color, group)
        self._persons[id] = person
        return person

    def add_system(
        self,
        id: ElementId,
        name: Name,
        description: Description | None = None,
        color: Color | None = None,
        group: Name | None = None,
    ) -> SoftwareSystem:
        self._ensure_new(id)
        self._ensure_group(group)
        _ensure_color(color)
        system = SoftwareSystem(id, name, description, color, group)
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
        self._ensure_arrow(source, target, None)
        if self._implicit is None and (from_side or to_side):
            raise OutsideView("sides", (source, target))
        relationship = Relationship(source, target, description, technology, from_side, to_side)
        self._relationships.append(relationship)
        self._forget_projections()
        return relationship

    def define_theme(self, kind: str, color: Color) -> Theme:
        """Raises ``UnknownTheme`` if ``kind`` is not an element kind."""
        if kind not in {k.value for k in ElementKind}:
            raise UnknownTheme(kind)
        _ensure_color(color)
        theme = Theme(ElementKind(kind), color)
        self._themes[theme.kind] = theme
        return theme

    def use_views(self) -> None:
        """Follow the rules of a file with written views: placement and sides go
        inside them, and an arrow may start or end at a system. ``add_view``
        does this too. Raises ``OutsideView`` if the model breaks those rules."""
        if self._implicit is None:
            return
        if self._implicit.placements:
            raise OutsideView("placements", tuple(self._implicit.placements))
        for r in self._relationships:
            if r.from_side or r.to_side:
                raise OutsideView("sides", (r.source, r.target))
        self._implicit = None

    def add_view(self, kind: str, scope: ElementId | None = None) -> View:
        """Add an empty view. Its scope must be declared already."""
        if kind not in {k.value for k in ViewKind}:
            raise UnknownViewKind(kind)
        view = ViewId(ViewKind(kind), scope)
        actual = _kind_of(self.element(scope)) if scope is not None else None
        if actual is not view.kind.scope_kind:
            raise WrongScope(view.kind, scope, actual)
        if view in self._views:
            raise DuplicateView(view)
        if len(self._views) >= MAX_VIEWS:
            raise TooManyViews(view, MAX_VIEWS)
        self.use_views()
        self._views[view] = View(view)
        self._forget_projections()
        return self._views[view]

    def place(
        self, element: ElementId, placement: AxisPlacement, view: ViewId | None = None
    ) -> None:
        """Add one axis constraint (the axis is implied by ``placement``)."""
        with self._changing(view) as changed:
            if changed is None:
                raise OutsideView("placements", (element,))
            self.element(element)
            target = target_of(placement)
            if target is not None:
                self._ensure_box(target, element, "place against", view)
            if view is None:
                for id in (element, target):
                    if id in self._components:
                        raise NotInView(id, None)
            else:
                self._ensure_box(element, element, "place", view)
            changed._place(element, placement)

    def hide(self, element: ElementId, view: ViewId) -> None:
        with self._changing(view) as changed:
            self.element(element)
            if element == view.scope:
                raise HiddenScope(element)
            self._ensure_box(element, element, "hide", view)
            changed._hide(element)
            self._forget_projections()

    def route_sides(
        self, source: ElementId, target: ElementId, sides: ArrowSides, view: ViewId
    ) -> None:
        """Set the sides of every arrow ``view`` draws from ``source`` to ``target``."""
        with self._changing(view) as changed:
            self._ensure_arrow(source, target, view)
            if sides == ArrowSides():
                raise MissingSides(source, target)
            changed._route_sides(source, target, sides)

    @contextmanager
    def _changing(self, view: ViewId | None) -> Iterator[View | None]:
        """The view to change, None for the implicit one of a model with views.
        A model error raised meanwhile gets the view's identity."""
        try:
            yield self._implicit if view is None else self.view(view)
        except ModelError as error:
            error.view = view
            raise

    def _ensure_new(self, id: ElementId) -> None:
        if self._is_declared(id):
            raise DuplicateElement(id)
        self._forget_projections()

    def _ensure_group(self, name: Name | None) -> None:
        if name is not None and name not in self._groups:
            raise UnknownGroup(name)

    def _ensure_declared(self, id: ElementId, referenced_by: ElementId) -> None:
        if not self._is_declared(id):
            raise UnknownElement(id, referenced_by=referenced_by)

    def _ensure_box(
        self, id: ElementId, referenced_by: ElementId, use: str, view: ViewId | None
    ) -> None:
        """``id`` is declared and is not a boundary in ``view``."""
        self._ensure_declared(id, referenced_by)
        if id not in self.boundaries(view):
            return
        if id in self._systems:
            has_members = any(c.system == id for c in self._containers.values())
            raise SystemReference(id, referenced_by, use, has_members)
        has_members = any(c.container == id for c in self._components.values())
        raise SystemReference(id, referenced_by, use, has_members, ElementKind.CONTAINER)

    def _ensure_arrow(self, source: ElementId, target: ElementId, view: ViewId | None) -> None:
        """An arrow can join ``source`` and ``target``, in ``view`` or, when it
        is None, outside any."""
        if view is None and self._implicit is None:
            self._ensure_declared(source, referenced_by=target)
            self._ensure_declared(target, referenced_by=source)
        else:
            self._ensure_box(source, target, "relate from", view)
            self._ensure_box(target, source, "relate to", view)
        if source == target:
            raise SelfRelationship(source)
        for outer, inner in ((source, target), (target, source)):
            if outer in self.ancestors(inner):
                raise ContainedRelationship(source, target, outer)

    def _is_declared(self, id: ElementId) -> bool:
        return any(id in elements for elements in self._elements)

    @property
    def _elements(self) -> tuple[dict[ElementId, Element], ...]:
        return self._persons, self._systems, self._containers, self._components

    @property
    def elements(self) -> tuple[Element, ...]:
        """People, systems, containers, then components, each in declaration order."""
        return tuple(e for elements in self._elements for e in elements.values())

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

    @property
    def groups(self) -> tuple[Name, ...]:
        return tuple(self._groups)

    def ancestors(self, id: ElementId) -> tuple[ElementId, ...]:
        """The elements that contain ``id``, innermost first."""
        element = self.element(id)
        if isinstance(element, Component):
            return (element.container, *self.ancestors(element.container))
        if isinstance(element, Container) and element.system is not None:
            return (element.system,)
        return ()

    def element(self, id: ElementId) -> Element:
        """Raises ``UnknownElement`` if ``id`` is not declared."""
        for elements in self._elements:
            if id in elements:
                return elements[id]
        raise UnknownElement(id)

    def placement_of(self, id: ElementId, view: ViewId | None = None) -> Placement:
        return self.view(view).placement_of(id)

    @property
    def views(self) -> tuple[View, ...]:
        """The written views in order, or the one implicit view, whose id is None."""
        return tuple(self._views.values()) if self._implicit is None else (self._implicit,)

    def view(self, id: ViewId | None) -> View:
        """Raises ``UnknownView`` if ``id`` was not added."""
        view = self._implicit if id is None else self._views.get(id)
        if view is None:
            raise UnknownView(id)
        return view

    def boundaries(self, view: ViewId | None = None) -> Collection[ElementId]:
        """The elements that ``view`` draws as boundaries, outer ones first."""
        if view is None:
            return self._systems.keys()
        if view.kind.draws_boundary:
            return (*reversed(self.ancestors(view.scope)), view.scope)
        return ()

    def check_view(self, view: ViewId) -> tuple[NotInView | NoSuchArrow, ...]:
        """What the lines of ``view`` name that it does not draw: each element
        it does not show, once, then each side line that matches no arrow."""
        return self._projector(view).mistakes()

    def project(self, view: ViewId | None = None) -> Projection:
        """What ``view`` shows; None is the implicit view. Raises the first of
        ``check_view``'s mistakes, if any."""
        for mistake in self.check_view(view) if view is not None else ():
            raise mistake
        return self._projector(view).project(lambda id: self._external_turns[id])

    def _projector(self, view: ViewId | None) -> Projector:
        if view not in self._projectors:
            self._projectors[view] = Projector(self, self.view(view))
        return self._projectors[view]

    def _forget_projections(self) -> None:
        self._projectors.clear()
        self._turns = None

    @property
    def _external_turns(self) -> dict[ElementId, int]:
        """The systems that are external in at least one view, numbered in
        declaration order."""
        if self._turns is None:
            external: set[ElementId] = set()
            for view in self._views:
                projector = self._projector(view)
                external.update(
                    id for id in projector.shown if projector.is_external(self.element(id))
                )
            ordered = [id for id in self._systems if id in external]
            self._turns = {id: turn for turn, id in enumerate(ordered)}
        return self._turns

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

