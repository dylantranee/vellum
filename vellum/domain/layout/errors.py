"""Layout errors. Like model errors, they carry element ids only."""

from __future__ import annotations


class LayoutError(Exception):
    """``at`` is the element whose placement caused the error."""

    def __init__(self, message: str, element_ids: tuple[str, ...], at: str) -> None:
        super().__init__(message)
        self.element_ids = element_ids
        self.at = at


class BoundaryOverlap(LayoutError):
    """A node that is not a member of ``boundary`` intersects it."""

    def __init__(self, node: str, boundary: str, at: str | None = None) -> None:
        super().__init__(
            f"'{node}' overlaps system '{boundary}'", (node, boundary), at or node
        )
        self.node = node
        self.boundary = boundary


class SystemOverlap(LayoutError):
    """Two boundaries intersect; ``system`` is the later one."""

    def __init__(self, system: str, other: str, at: str | None = None) -> None:
        super().__init__(
            f"system '{system}' overlaps system '{other}'", (system, other), at or system
        )
        self.system = system
        self.other = other


class NodeOverlap(LayoutError):
    """Two nodes were placed so that they intersect; ``node`` is the later one."""

    def __init__(self, node: str, other: str, at: str | None = None) -> None:
        super().__init__(f"'{node}' overlaps '{other}'", (node, other), at or node)
        self.node = node
        self.other = other
