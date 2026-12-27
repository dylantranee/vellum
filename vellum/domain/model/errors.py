"""Domain errors. They carry element ids only; source positions are mapped later."""

from __future__ import annotations

from collections.abc import Iterable

from vellum.domain.model.invalid import ModelError
from vellum.domain.model.values import (
    Axis,
    COLOR_NAMES,
    Color,
    Description,
    ElementId,
    ElementKind,
    Name,
    ViewId,
    ViewKind,
)


def _either(words: Iterable[str]) -> str:
    *most, last = words
    return f"{', '.join(most)} or {last}" if most else last


class DuplicateElement(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' is already declared", (element_id,))
        self.element_id = element_id


class UnknownElement(ModelError):
    def __init__(self, element_id: ElementId, referenced_by: ElementId | None = None) -> None:
        ids = (element_id,) if referenced_by is None else (referenced_by, element_id)
        super().__init__(f"unknown element '{element_id}'", ids)
        self.element_id = element_id
        self.referenced_by = referenced_by


class SystemReference(ModelError):
    """``use`` is "place against" or "place"."""

    def __init__(
        self,
        boundary_id: ElementId,
        referenced_by: ElementId,
        use: str,
        has_members: bool,
        kind: ElementKind = ElementKind.SYSTEM,
    ) -> None:
        member = "container" if kind is ElementKind.SYSTEM else "component"
        super().__init__(
            f"{use} a {member} of '{boundary_id}', not the {kind.value}"
            if has_members
            else f"'{boundary_id}' has no {member}s to {use}",
            (referenced_by, boundary_id),
        )
        self.element_id = boundary_id
        self.referenced_by = referenced_by
        self.use = use
        self.kind = kind


class DuplicateRelationship(ModelError):
    def __init__(self, source: ElementId, target: ElementId, description: Description) -> None:
        super().__init__(
            f'{source} -> {target} "{description}" is already drawn', (source, target)
        )
        self.source = source
        self.target = target
        self.description = description


class SelfRelationship(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' cannot relate to itself", (element_id,))
        self.element_id = element_id


class ContainedRelationship(ModelError):
    def __init__(self, source: ElementId, target: ElementId, outer: ElementId) -> None:
        inner = target if outer == source else source
        super().__init__(f"'{outer}' contains '{inner}'; no arrow can join them", (source, target))
        self.source = source
        self.target = target
        self.outer = outer
        self.inner = inner


class PlacementCycle(ModelError):
    def __init__(self, path: tuple[ElementId, ...]) -> None:
        joined = ", ".join(str(p) for p in path)
        super().__init__(f"placement cycle: {joined}", path)
        self.path = path


class SelfPlacement(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' cannot be placed against itself", (element_id,))
        self.element_id = element_id


class ConflictingPlacement(ModelError):
    def __init__(self, element_id: ElementId, axis: Axis) -> None:
        super().__init__(
            f"'{element_id}' is already placed on the {axis.value} axis",
            (element_id,),
        )
        self.element_id = element_id
        self.axis = axis


class UnknownTheme(ModelError):
    def __init__(self, kind: str) -> None:
        super().__init__(
            f"unknown kind '{kind}'; expected {_either(k.value for k in ElementKind)}", ()
        )
        self.kind = kind


class DuplicateTheme(ModelError):
    def __init__(self, kind: ElementKind) -> None:
        super().__init__(f"{kind.value} is already themed", ())
        self.kind = kind


class InvalidColor(ModelError):
    def __init__(self, color: Color) -> None:
        super().__init__(
            f"invalid color '{color}'; expected #rgb or #rrggbb"
            if color.value.startswith("#")
            else f"unknown color '{color}'; expected {_either((*COLOR_NAMES, '#rrggbb'))}",
            (),
        )
        self.color = color


class NotInView(ModelError):
    """With ``unjoined`` an arrow is all it lacks to be drawn there."""

    def __init__(self, element_id: ElementId, view: ViewId, unjoined: bool = False) -> None:
        where = f"the {view.kind.value} drawing of '{view.scope}'" if view.scope else "the landscape"
        message = f"'{element_id}' is not in {where}"
        if unjoined and view.scope:
            member = {ViewKind.CONTAINERS: "a container of ", ViewKind.COMPONENTS: "a component of "}
            message += f"; no arrow joins it to {member.get(view.kind, '')}'{view.scope}'"
        super().__init__(message, (element_id,))
        self.element_id = element_id
        self.view = view


class NoDrawing(ModelError):
    """Placed in the braces of what holds nothing to draw."""

    def __init__(self, element_id: ElementId, view: ViewId) -> None:
        super().__init__(
            f"'{view.scope}' has no {view.kind.value} drawing to place '{element_id}' in", (element_id,)
        )
        self.element_id = element_id
        self.view = view


class DuplicateGroup(ModelError):
    def __init__(self, name: Name) -> None:
        super().__init__(f'group "{name.value}" is already declared', ())
        self.name = name


class UnknownGroup(ModelError):
    def __init__(self, name: Name) -> None:
        super().__init__(f'unknown group "{name.value}"', ())
        self.name = name


class UnknownView(ModelError):
    """A bug in the caller, not a mistake in the source."""

    def __init__(self, view: ViewId | None) -> None:
        super().__init__(f"unknown view {view}", ())
        self.view = view
