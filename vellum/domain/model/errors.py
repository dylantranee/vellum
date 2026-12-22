"""Domain errors. They carry element ids only; source positions are mapped later."""

from __future__ import annotations

from collections.abc import Iterable

from vellum.domain.model.values import Axis, Color, ElementId, ElementKind, ViewId


def _either(words: Iterable[str]) -> str:
    *most, last = words
    return f"{', '.join(most)} or {last}" if most else last


class ModelError(Exception):
    """``view`` is the view being changed, None outside a written view."""

    view: ViewId | None = None

    def __init__(self, message: str, element_ids: tuple[ElementId, ...]) -> None:
        super().__init__(message)
        self.element_ids = element_ids


class DuplicateElement(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' is already declared", (element_id,))
        self.element_id = element_id


class UnknownElement(ModelError):
    """``element_id`` is referenced (by ``referenced_by``, if any) but not declared."""

    def __init__(self, element_id: ElementId, referenced_by: ElementId | None = None) -> None:
        ids = (element_id,) if referenced_by is None else (referenced_by, element_id)
        super().__init__(f"unknown element '{element_id}'", ids)
        self.element_id = element_id
        self.referenced_by = referenced_by


class SystemReference(ModelError):
    """A system is a boundary, not a node: it cannot be related or placed against.
    ``use`` says how it was referenced: "relate to", "relate from" or "place against"."""

    def __init__(
        self, system_id: ElementId, referenced_by: ElementId, use: str, has_containers: bool
    ) -> None:
        super().__init__(
            f"{use} a container of '{system_id}', not the system"
            if has_containers
            else f"'{system_id}' has no containers to {use}",
            (referenced_by, system_id),
        )
        self.element_id = system_id
        self.referenced_by = referenced_by


class SelfRelationship(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' cannot relate to itself", (element_id,))
        self.element_id = element_id


class ContainedRelationship(ModelError):
    """An arrow would join ``inner`` and ``outer``, an element that contains it."""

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
    """A theme names an element kind that does not exist."""

    def __init__(self, kind: str) -> None:
        super().__init__(
            f"unknown kind '{kind}'; expected {_either(k.value for k in ElementKind)}", ()
        )
        self.kind = kind


class InvalidColor(ModelError):
    """A color is not a ``#rgb`` or ``#rrggbb`` hex value."""

    def __init__(self, color: Color) -> None:
        super().__init__(f"invalid color '{color}'; expected #rgb or #rrggbb", ())
        self.color = color


class NotInView(ModelError):
    """A line names ``element_id``, which its view does not show. ``view`` is None
    for a component placed, or placed against, outside a view."""

    def __init__(self, element_id: ElementId, view: ViewId | None) -> None:
        super().__init__(
            f"'{element_id}' is a component; it is only drawn in a view"
            if view is None
            else f"'{element_id}' is not in this view",
            (element_id,),
        )
        self.element_id = element_id
        self.view = view
