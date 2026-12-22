"""Layout errors. Like model errors, they carry element ids only."""

from __future__ import annotations


def _named(id: str) -> str:
    """``id`` in quotes; a group's is its name in quotes already."""
    return id if id.startswith('"') else f"'{id}'"


class LayoutError(Exception):
    """``at`` is the element whose placement caused the error."""

    def __init__(self, message: str, element_ids: tuple[str, ...], at: str) -> None:
        super().__init__(message)
        self.element_ids = element_ids
        self.at = at


class BoundaryOverlap(LayoutError):
    """A node that is not inside ``boundary`` intersects it. ``kind`` is the
    boundary's own word, "system", "container" or "group". ``grown_by`` is an unplaced
    member without which the boundary would not reach the node."""

    def __init__(
        self,
        node: str,
        boundary: str,
        kind: str,
        at: str | None = None,
        *,
        grown_by: str | None = None,
    ) -> None:
        message = f"'{node}' overlaps {kind} {_named(boundary)}"
        if grown_by is not None:
            message += f", which grew to hold '{grown_by}'"
        super().__init__(message, (node, boundary), at or node)
        self.node = node
        self.boundary = boundary


class BoundariesOverlap(LayoutError):
    """Two boundaries, neither inside the other, intersect; ``boundary`` is the
    later one. ``kind`` and ``other_kind`` are their own words."""

    def __init__(
        self, boundary: str, kind: str, other: str, other_kind: str, at: str | None = None
    ) -> None:
        super().__init__(
            f"{kind} {_named(boundary)} overlaps {other_kind} {_named(other)}",
            (boundary, other),
            at or boundary,
        )
        self.boundary = boundary
        self.other = other


class NodeOverlap(LayoutError):
    """Two nodes were placed so that they intersect; ``node`` is the later one."""

    def __init__(self, node: str, other: str, at: str | None = None) -> None:
        super().__init__(f"'{node}' overlaps '{other}'", (node, other), at or node)
        self.node = node
        self.other = other
