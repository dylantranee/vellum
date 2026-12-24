"""Like model errors, these carry element ids only."""

from __future__ import annotations


def named(id: str) -> str:
    """A group's id is its name in quotes already."""
    return id if id.startswith('"') else f"'{id}'"


class LayoutError(Exception):
    """``at`` is the element whose placement caused the error. ``short_gap`` is set when a
    larger gap in that placement would clear a boundary."""

    short_gap = False

    def __init__(self, message: str, element_ids: tuple[str, ...], at: str) -> None:
        super().__init__(message)
        self.element_ids = element_ids
        self.at = at


class BoundaryOverlap(LayoutError):
    """``grown_by`` is an unplaced member without which the boundary would not reach the node."""

    def __init__(
        self,
        node: str,
        boundary: str,
        kind: str,
        at: str | None = None,
        *,
        grown_by: str | None = None,
    ) -> None:
        message = f"'{node}' overlaps {kind} {named(boundary)}"
        if grown_by is not None:
            message += f", which grew to hold '{grown_by}'"
        super().__init__(message, (node, boundary), at or node)
        self.node = node
        self.boundary = boundary


class BoundariesOverlap(LayoutError):
    def __init__(
        self, boundary: str, kind: str, other: str, other_kind: str, at: str | None = None
    ) -> None:
        super().__init__(
            f"{kind} {named(boundary)} overlaps {other_kind} {named(other)}",
            (boundary, other),
            at or boundary,
        )
        self.boundary = boundary
        self.other = other


class NodeOverlap(LayoutError):
    def __init__(self, node: str, other: str, at: str | None = None) -> None:
        super().__init__(f"'{node}' overlaps '{other}'", (node, other), at or node)
        self.node = node
        self.other = other
