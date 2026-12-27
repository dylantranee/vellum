from __future__ import annotations

from collections.abc import Callable, Collection, Iterable
from typing import TYPE_CHECKING

from vellum.domain.model.entities import Component, Container, Element, Person, SoftwareSystem
from vellum.domain.model.errors import NotInView
from vellum.domain.model.projection import Projection, ShownArrow, ShownBoundary, ShownBox, ShownGroup
from vellum.domain.model.values import ArrowSides, ElementId, Name, Placement, ViewKind
from vellum.domain.model.view import View

if TYPE_CHECKING:
    from vellum.domain.model.c4model import C4Model


class Projector:
    def __init__(self, model: C4Model, view: View, outer: Iterable[View]) -> None:
        self._model = model
        self._view = view
        self._boundaries: Collection[ElementId] = model.boundaries(view.id)
        self.centre = self._centre()
        self._stand_ins: dict[ElementId, ElementId | None] = {}
        self._joined = [
            (index, r, source, target)
            for index, r in enumerate(model.relationships)
            if (source := self._stand_in(r.source)) is not None
            and (target := self._stand_in(r.target)) is not None
            and source != target
        ]
        self.shown = self._found()
        self.placements = view.with_outer(outer, self.shown)

    def _centre(self) -> ElementId | None:
        id = self._view.id
        if id is not None:
            return id.scope if id.kind is ViewKind.CONTEXT else None
        systems = (e.id for e in self._model.elements if isinstance(e, SoftwareSystem))
        return next(systems, None)

    def _stand_in(self, id: ElementId) -> ElementId | None:
        """The outermost of ``id`` and what contains it that is not a boundary here."""
        if id not in self._stand_ins:
            path = (id, *self._model.ancestors(id))
            self._stand_ins[id] = next(
                (outer for outer in reversed(path) if outer not in self._boundaries), None
            )
        return self._stand_ins[id]

    def _found(self) -> set[ElementId]:
        id = self._view.id
        if id is None or id.scope is None or self._view.whole:
            boxes = {self._stand_in(e.id) for e in self._model.elements}
            return {box for box in boxes if box is not None}
        if id.kind is ViewKind.CONTEXT:
            own = {id.scope}
        else:
            own = {e.id for e in self._model.elements if _parent(e) == id.scope}
        found = set(own)
        for _, _, source, target in self._joined:
            if source in own:
                found.add(target)
            if target in own:
                found.add(source)
        return found

    def is_external(self, element: Element) -> bool:
        id = self._view.id
        return (
            isinstance(element, SoftwareSystem)
            and (id is None or id.kind is not ViewKind.LANDSCAPE)
            and element.id != self.centre
        )

    def project(self, turn: Callable[[ElementId], int | None]) -> Projection:
        declared = {e.id: at for at, e in enumerate(self._model.elements)}

        def place(element: Element) -> tuple[int, int]:
            """A component stands where its container is declared."""
            of = element.container if isinstance(element, Component) else None
            return self._rank(element), declared[of or element.id]

        elements = [e for e in self._model.elements if e.id in self.shown]
        elements.sort(key=place)
        return Projection(
            view=self._view.id,
            boxes=tuple(self._box(e, turn) for e in elements),
            boundaries=self._shown_boundaries(elements),
            arrows=self.arrows(),
            groups=self._shown_groups(elements),
            centre=self.centre,
        )

    def _shown_groups(self, elements: list[Element]) -> tuple[ShownGroup, ...]:
        if self._view.id is None or self._view.id.kind is not ViewKind.LANDSCAPE:
            return ()
        groups = [
            ShownGroup(name, tuple(e.id for e in elements if _group(e) == name))
            for name in self._model.groups
        ]
        return tuple(group for group in groups if group.members)

    def _rank(self, element: Element) -> int:
        if isinstance(element, Person):
            return 0
        if self._view.id is None:
            return 2 if isinstance(element, SoftwareSystem) else 1
        return 1 if element.id == self._view.id.scope or _parent(element) is not None else 2

    def _box(self, element: Element, turn: Callable[[ElementId], int | None]) -> ShownBox:
        placement = self.placements.get(element.id, Placement())
        if self.is_external(element):
            return ShownBox(element, placement, element.color, turn(element.id))
        color = self._model.color_of(element.id)
        return ShownBox(element, placement, color, elsewhere=turn(element.id))

    def _shown_boundaries(self, elements: list[Element]) -> tuple[ShownBoundary, ...]:
        members: dict[ElementId, list[ElementId]] = {id: [] for id in self._boundaries}
        for element in elements:
            parent = _parent(element)
            if parent is not None:
                members[parent].append(element.id)
        scope = self._view.id.scope if self._view.id is not None else None
        boundaries = []
        for id in self._boundaries:
            element = self._model.element(id)
            assert isinstance(element, (SoftwareSystem, Container))
            if id != scope and not members[id]:
                continue  # It would hold the scope alone.
            parent = _parent(element)
            if parent is not None and not members[parent]:
                parent = None
            color = self._model.color_of(id)
            boundaries.append(ShownBoundary(element, tuple(members[id]), parent, color))
        return tuple(boundaries)

    def arrows(self) -> tuple[ShownArrow, ...]:
        drawn = [j for j in self._joined if j[2] in self.shown and j[3] in self.shown]
        written = {
            frozenset((source, target))
            for _, r, source, target in drawn
            if (r.source, r.target) == (source, target)
        }
        arrows = []
        lifted = set()
        for index, r, source, target in drawn:
            if (r.source, r.target) != (source, target):
                key = (source, target, r.description, r.technology)
                if frozenset((source, target)) in written or key in lifted:
                    continue
                lifted.add(key)
            own = (r.source, r.target) == (source, target)
            sides = ArrowSides(r.from_side, r.to_side) if own else ArrowSides()
            arrows.append(
                ShownArrow(
                    index,
                    source,
                    target,
                    r.description,
                    r.technology,
                    sides.from_side,
                    sides.to_side,
                )
            )
        return tuple(arrows)

    def not_drawn(self, inside: View) -> tuple[NotInView, ...]:
        """What the lines of ``inside`` name that does not show here."""
        assert self._view.id is not None
        missing = dict.fromkeys(id for id in inside.named if id not in self.shown)
        return tuple(NotInView(id, self._view.id, self._stand_in(id) == id) for id in missing)


def _group(element: Element) -> Name | None:
    return element.group if isinstance(element, (Person, SoftwareSystem)) else None


def _parent(element: Element) -> ElementId | None:
    if isinstance(element, Component):
        return element.container
    return element.system if isinstance(element, Container) else None
