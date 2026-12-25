"""Invariants (enforced here, tested at this seam):
- ids are unique
- relationship and boundary references exist; no element relates to itself
- no two relationships share both ends and their description
- each container belongs to at most one system, each component to one container
- group names are unique, and each person and system is in at most one group
- no relationship joins an element and one that contains it
- themes are valid, one for each kind
- each view's kind and scope are unique, and the scope is of the kind it takes
- within a view, each element has at most one constraint per axis, placement has
  no cycles, and the scope is not hidden
- the model makes the views nobody wrote: a landscape once a group has members, the first
  system in its context unless a context is written, then the containers and the components
- the context it makes shows everything else around the system, unless a landscape does
- placement and arrow sides outside a view hold in every view that shows both ends,
  unless the view has its own for that element or arrow
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterator, Mapping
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
    DuplicateRelationship,
    DuplicateTheme,
    DuplicateView,
    HiddenScope,
    InvalidColor,
    MissingSides,
    NoDrawing,
    NotInView,
    ModelError,
    SelfRelationship,
    SystemReference,
    TooManyViews,
    UnknownElement,
    UnknownGroup,
    UnknownTheme,
    UnknownView,
    UnknownViewKind,
    ViewMistake,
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
from vellum.domain.model.view import View


_HEX_COLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")

MAX_VIEWS = 50
_LANDSCAPE = ViewId(ViewKind.LANDSCAPE)


class C4Model:
    def __init__(self) -> None:
        self._groups: dict[Name, None] = {}
        self._persons: dict[ElementId, Person] = {}
        self._systems: dict[ElementId, SoftwareSystem] = {}
        self._containers: dict[ElementId, Container] = {}
        self._components: dict[ElementId, Component] = {}
        self._relationships: list[Relationship] = []
        self._drawn: set[tuple[ElementId, ElementId, Description]] = set()
        self._themes: dict[ElementKind, Theme] = {}
        self._declared = View(None)
        self._inside: dict[ViewId, View] = {}
        self._views: dict[ViewId, View] = {}
        self._all_views: dict[ViewId | None, View] | None = None
        self._projectors: dict[ViewId | None, Projector] = {}
        self._turns: dict[ElementId, int] | None = None

    def add_group(self, name: Name) -> None:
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
        if (source, target, description) in self._drawn:
            raise DuplicateRelationship(source, target, description)
        self._drawn.add((source, target, description))
        relationship = Relationship(source, target, description, technology, from_side, to_side)
        self._relationships.append(relationship)
        self._forget_projections()
        return relationship

    def define_theme(self, kind: str, color: Color) -> Theme:
        if kind not in {k.value for k in ElementKind}:
            raise UnknownTheme(kind)
        theme = Theme(ElementKind(kind), color)
        if theme.kind in self._themes:
            raise DuplicateTheme(theme.kind)
        _ensure_color(color)
        self._themes[theme.kind] = theme
        return theme

    def add_view(self, kind: str, scope: ElementId | None = None) -> View:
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
        self._views[view] = View(view)
        self._forget_projections()
        return self._views[view]

    def place(
        self, element: ElementId, placement: AxisPlacement, view: ViewId | None = None
    ) -> None:
        with self._changing(view) as changed:
            self._ensure_placeable(element, placement, view)
            changed._place(element, placement)
            self._forget_projections()

    def place_inside(
        self, scope: ElementId | None, element: ElementId, placement: AxisPlacement
    ) -> ViewId:
        """For the drawing of what ``scope`` holds, written or not. None is a group, and every
        group is for the one landscape. Returns the drawing's id."""
        view = _LANDSCAPE
        if scope is not None:
            kind = _kind_of(self.element(scope))
            view = ViewId(next(k for k in ViewKind if k.draws_boundary and k.scope_kind is kind), scope)
        with self._changing(self._inside.setdefault(view, View(view))) as changed:
            self._ensure_placeable(element, placement, view)
            changed._place(element, placement)
            self._forget_projections()
        return view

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
        with self._changing(view) as changed:
            self._ensure_arrow(source, target, view)
            if sides == ArrowSides():
                raise MissingSides(source, target)
            changed._route_sides(source, target, sides)

    @contextmanager
    def _changing(self, view: View | ViewId | None) -> Iterator[View]:
        """None is for what is declared outside the views. Only a written view changes."""
        id = view.id if isinstance(view, View) else view
        try:
            changed = view if isinstance(view, View) else self._declared if view is None else self._views.get(view)
            if changed is None:
                raise UnknownView(id)
            yield changed
        except ModelError as error:
            error.view = id
            raise

    def _ensure_placeable(
        self, element: ElementId, placement: AxisPlacement, view: ViewId | None
    ) -> None:
        self.element(element)
        self._ensure_box(placement.target, element, "place against", view)
        self._ensure_box(element, element, "place", view)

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
        self._ensure_declared(id, referenced_by)
        if id not in self.boundaries(view):
            return
        if id in self._systems:
            has_members = any(c.system == id for c in self._containers.values())
            raise SystemReference(id, referenced_by, use, has_members)
        has_members = any(c.container == id for c in self._components.values())
        raise SystemReference(id, referenced_by, use, has_members, ElementKind.CONTAINER)

    def _ensure_arrow(self, source: ElementId, target: ElementId, view: ViewId | None) -> None:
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
        """People, systems, containers, then components."""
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
        """Innermost first."""
        element = self.element(id)
        if isinstance(element, Component):
            return (element.container, *self.ancestors(element.container))
        if isinstance(element, Container) and element.system is not None:
            return (element.system,)
        return ()

    def element(self, id: ElementId) -> Element:
        for elements in self._elements:
            if id in elements:
                return elements[id]
        raise UnknownElement(id)

    def placement_of(self, id: ElementId, view: ViewId | None = None) -> Placement:
        """Where ``view`` itself places it or, for None, its declaration."""
        return (self._declared if view is None else self.view(view)).placement_of(id)

    @property
    def views(self) -> tuple[View, ...]:
        return tuple(self._shown_views.values())

    @property
    def _shown_views(self) -> Mapping[ViewId | None, View]:
        if self._all_views is None:
            made = self._made_views()
            if not self._views and len(made) == 1 and not self._has_grouped:
                made = [self._declared]
            views = [*self._views.values(), *made[: MAX_VIEWS - len(self._views)]]
            self._all_views = {view.id: view for view in sorted(views, key=self._view_order())}
        return self._all_views

    def _made_views(self) -> list[View]:
        """The views that the model calls for and nobody wrote."""
        systems = dict.fromkeys(c.system for c in self._containers.values() if c.system is not None)
        containers = dict.fromkeys(c.container for c in self._components.values())
        inside = [
            *(ViewId(ViewKind.CONTAINERS, id) for id in systems),
            *(ViewId(ViewKind.COMPONENTS, id) for id in containers),
        ]
        made = [View(id) for id in inside if id not in self._views]
        written = {view.kind for view in self._views}
        main = next(iter(systems or self._systems), None)
        landscape = main is None or self._has_grouped or ViewKind.LANDSCAPE in written
        if main is not None and ViewKind.CONTEXT not in written:
            made.insert(0, View(ViewId(ViewKind.CONTEXT, main), whole=not landscape))
        if landscape and ViewKind.LANDSCAPE not in written:
            made.insert(0, View(_LANDSCAPE))
        return made

    @property
    def _has_grouped(self) -> bool:
        return any(element.group for element in (*self._persons.values(), *self._systems.values()))

    def _view_order(self) -> Callable[[View], tuple[int, int]]:
        """From the widest kind to the closest, then as their scopes are declared."""
        kinds = {kind: n for n, kind in enumerate(ViewKind)}
        declared = {element.id: n for n, element in enumerate(self.elements)}
        return lambda view: (
            (0, 0) if view.id is None else (kinds[view.id.kind], declared.get(view.id.scope, 0))
        )

    def view(self, id: ViewId | None) -> View:
        view = self._shown_views.get(id)
        if view is None:
            raise UnknownView(id)
        return view

    def boundaries(self, view: ViewId | None = None) -> Collection[ElementId]:
        """Outer ones first."""
        if view is not None and view.kind.draws_boundary:
            return (*reversed(self.ancestors(view.scope)), view.scope)
        return ()

    def check_view(self, view: ViewId) -> tuple[ViewMistake, ...]:
        """Each element it does not show, once, then each side line that matches no arrow."""
        return self._projector(view).mistakes()

    def check_inside(self) -> tuple[NotInView | NoDrawing, ...]:
        """What the placements in the braces of a group, a system or a container name that its
        drawing does not show."""
        found: list[NotInView | NoDrawing] = []
        for id, inside in self._inside.items():
            if id in self._shown_views:
                found.extend(self._projector(id).not_drawn(inside))
            elif inside.placements and id.scope is not None:
                found.append(NoDrawing(next(iter(inside.placements)), id))
        return tuple(found)

    def project(self, view: ViewId | None = None) -> Projection:
        """Lines of the view that are among ``check_view``'s mistakes are left out."""
        return self._projector(view).project(self._external_turns.get)

    def idle_placements(self) -> tuple[tuple[ElementId, ElementId], ...]:
        """Each element declared with a placement against one that no view shows it with.
        Hiding either does not count."""
        found = [p.shown | p.hidden for p in (self._projector(view.id) for view in self.views)]
        return tuple(
            (id, target)
            for id, placement in self._declared.placements.items()
            for target in dict.fromkeys(placement.targets)
            if not any({id, target} <= ids for ids in found)
        )

    def undrawn_arrows(self) -> tuple[int, ...]:
        """Indexes in ``relationships`` of those no view draws, not even between what holds
        their ends. Hiding an end does not count."""
        drawn = set().union(*(self._projector(view.id).joined for view in self.views))
        return tuple(n for n in range(len(self._relationships)) if n not in drawn)

    def _projector(self, view: ViewId | None) -> Projector:
        if view not in self._projectors:
            self._projectors[view] = Projector(self, self.view(view), self._outer(view))
        return self._projectors[view]

    def _outer(self, view: ViewId | None) -> tuple[View, ...]:
        """Where what ``view`` does not place itself may be placed, nearest first."""
        inside = self._inside.get(view) if view is not None else None
        return (inside, self._declared) if inside is not None else (self._declared,)

    def _forget_projections(self) -> None:
        self._projectors.clear()
        self._all_views = None
        self._turns = None

    @property
    def _external_turns(self) -> dict[ElementId, int]:
        if self._turns is None:
            external: set[ElementId] = set()
            for view in self.views:
                projector = self._projector(view.id)
                external.update(
                    id for id in projector.shown if projector.is_external(self.element(id))
                )
            ordered = [id for id in self._systems if id in external]
            self._turns = {id: turn for turn, id in enumerate(ordered)}
        return self._turns

    def color_of(self, id: ElementId) -> Color | None:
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

