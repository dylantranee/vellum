"""Domain errors. They carry element ids only; source positions are mapped later."""

from __future__ import annotations

from collections.abc import Iterable

from vellum.domain.model.values import Axis, Color, ElementId, ElementKind, Name, ViewId, ViewKind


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
    """``element_id``, a system or a container, is a boundary where it is used,
    not a box. ``use`` says how it was referenced: "relate to", "relate from",
    "place against", "place" or "hide"."""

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


class NoSuchArrow(ModelError):
    """A side line of ``view`` matches no arrow drawn there."""

    def __init__(self, source: ElementId, target: ElementId, view: ViewId) -> None:
        super().__init__(f"no arrow {source} -> {target} in this view", (source, target))
        self.source = source
        self.target = target
        self.view = view


class OutsideView(ModelError):
    """Placement or sides given outside a view in a model that has views."""

    def __init__(self, what: str, element_ids: tuple[ElementId, ...]) -> None:
        super().__init__(f"{what} go inside a view", element_ids)


class UnknownViewKind(ModelError):
    """A view is of a kind that does not exist."""

    def __init__(self, kind: str) -> None:
        super().__init__(
            f"unknown view '{kind}'; expected {_either(k.value for k in ViewKind)}", ()
        )
        self.kind = kind


class WrongScope(ModelError):
    """A view has no scope, one it does not take, or one of the wrong kind.
    ``actual`` is the kind of ``scope``; both are None when it is missing."""

    def __init__(
        self, kind: ViewKind, scope: ElementId | None, actual: ElementKind | None
    ) -> None:
        expected = kind.scope_kind
        if expected is None:
            message = f"a {kind.value} view takes no scope"
        elif scope is None:
            message = f"expected a {expected.value} after 'view {kind.value}'"
        else:
            message = f"'{scope}' is a {actual.value}; a {kind.value} view takes a {expected.value}"
        super().__init__(message, () if scope is None else (scope,))
        self.kind = kind
        self.scope = scope
        self.actual = actual


class DuplicateGroup(ModelError):
    def __init__(self, name: Name) -> None:
        super().__init__(f'group "{name.value}" is already declared', ())
        self.name = name


class UnknownGroup(ModelError):
    def __init__(self, name: Name) -> None:
        super().__init__(f'unknown group "{name.value}"', ())
        self.name = name


class DuplicateView(ModelError):
    def __init__(self, view: ViewId) -> None:
        super().__init__(f"view {view} is already declared", ())
        self.view = view


class TooManyViews(ModelError):
    def __init__(self, view: ViewId, limit: int) -> None:
        super().__init__(f"a file has at most {limit} views", ())
        self.view = view
        self.limit = limit


class UnknownView(ModelError):
    """The caller used a view it never added: a bug, not a mistake in the source."""

    def __init__(self, view: ViewId | None) -> None:
        super().__init__(f"unknown view {view}", ())
        self.view = view


class HiddenScope(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' is what the view shows; it cannot be hidden", (element_id,))
        self.element_id = element_id


class AlreadyHidden(ModelError):
    def __init__(self, element_id: ElementId) -> None:
        super().__init__(f"'{element_id}' is already hidden", (element_id,))
        self.element_id = element_id


class MissingSides(ModelError):
    """A side line sets neither side."""

    def __init__(self, source: ElementId, target: ElementId) -> None:
        super().__init__(f"expected from= or to= for {source} -> {target}", (source, target))
        self.source = source
        self.target = target


class ConflictingSides(ModelError):
    """Two side lines of one view are for the same arrows."""

    def __init__(self, source: ElementId, target: ElementId) -> None:
        super().__init__(f"the sides of {source} -> {target} are already set", (source, target))
        self.source = source
        self.target = target
