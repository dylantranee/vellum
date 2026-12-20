"""Layout errors. Like model errors, they carry element ids only."""

from __future__ import annotations


class LayoutError(Exception):
    def __init__(self, message: str, element_ids: tuple[str, ...]) -> None:
        super().__init__(message)
        self.element_ids = element_ids


class BoundaryOverlap(LayoutError):
    """A node that is not a member of ``boundary`` intersects it."""

    def __init__(self, node: str, boundary: str) -> None:
        super().__init__(f"'{node}' overlaps the boundary of '{boundary}'", (node, boundary))
        self.node = node
        self.boundary = boundary


class NodeOverlap(LayoutError):
    """Two nodes were placed so that they intersect; ``node`` is the later one."""

    def __init__(self, node: str, other: str) -> None:
        super().__init__(f"'{node}' overlaps '{other}'", (node, other))
        self.node = node
        self.other = other
