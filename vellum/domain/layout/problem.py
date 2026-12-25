"""The layout context is independent of the C4 model: ids are plain strings and
text arrives already wrapped and measured (the layout never measures text).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from enum import Enum

from vellum.domain.layout.geometry import Side, Size


@dataclass(frozen=True)
class TextLine:
    """``baseline`` is measured from the top of the block; ``role`` is "name", "meta",
    "desc" or "label"."""

    text: str
    role: str
    font_size: float
    bold: bool
    baseline: float


@dataclass(frozen=True)
class TextBlock:
    lines: tuple[TextLine, ...]
    size: Size

    @staticmethod
    def empty() -> TextBlock:
        return TextBlock((), Size(0, 0))


# The router wraps edge labels to a width that depends on the route, so the
# application injects this callable: (paragraphs, max_width) -> wrapped block.
LabelWrapper = Callable[[Sequence[str], float], TextBlock]


class Axis(Enum):
    X = "x"
    Y = "y"


class Direction(Enum):
    LEFT_OF = "left-of"
    RIGHT_OF = "right-of"
    ABOVE = "above"
    BELOW = "below"

    @property
    def axis(self) -> Axis:
        return Axis.X if self in (Direction.LEFT_OF, Direction.RIGHT_OF) else Axis.Y


class Alignment(Enum):
    LEFT = "align-left"
    RIGHT = "align-right"
    CENTER = "align-center"
    TOP = "align-top"
    BOTTOM = "align-bottom"
    MIDDLE = "align-middle"

    @property
    def axis(self) -> Axis:
        if self in (Alignment.LEFT, Alignment.RIGHT, Alignment.CENTER):
            return Axis.X
        return Axis.Y


@dataclass(frozen=True)
class DirectionalConstraint:
    """``gap`` may be made larger, for a label or to clear a boundary, when it ``grows``."""

    direction: Direction
    target: str
    gap: float
    grows: bool = False

    @property
    def axis(self) -> Axis:
        return self.direction.axis


@dataclass(frozen=True)
class AlignedConstraint:
    alignment: Alignment
    target: str

    @property
    def axis(self) -> Axis:
        return self.alignment.axis


@dataclass(frozen=True)
class AbsoluteConstraint:
    axis: Axis
    value: float


AxisConstraint = DirectionalConstraint | AlignedConstraint | AbsoluteConstraint


@dataclass(frozen=True)
class LayoutNode:
    """``kind`` is "person" | "system" | "container" | "component"; ``shape`` is
    "person" | "box" | "terminal" | "browser" | "database" | "component".

    ``column``, left to right from 0, is where the node goes when it has no constraint
    or only one on its height; without a column it goes in the row. Either every node
    of a problem has a column or none has.
    """

    id: str
    kind: str
    size: Size
    shape: str = "box"
    color: str = "#000000"
    text: TextBlock = field(default_factory=TextBlock.empty)
    x: AxisConstraint | None = None
    y: AxisConstraint | None = None
    column: int | None = None


@dataclass(frozen=True)
class LayoutBoundary:
    """A nested boundary's members are listed only on it, not on its ``parent``.

    ``kind`` is "system", "container" or "group". The id of a group is its name in
    quotes, which no other id can be.
    """

    id: str
    members: tuple[str, ...]
    color: str = "#000000"
    text: TextBlock = field(default_factory=TextBlock.empty)
    parent: str | None = None
    kind: str = "system"


@dataclass(frozen=True)
class LayoutEdge:
    """``label`` holds the paragraphs to wrap: description, then "[tech]"."""

    source: str
    target: str
    label: tuple[str, ...] = ()
    from_side: Side | None = None
    to_side: Side | None = None


@dataclass(frozen=True)
class LayoutProblem:
    """``grouped`` keeps each boundary's members together in the row of nodes with neither
    a constraint nor a column, with 80 px more per boundary line crossed.

    The row is lined up by the middle, with ``beside`` in a column left of it, and makes
    room for the placed nodes. None lines it up by the top, and once a node is placed,
    ``grouped`` puts those that nothing is placed against below the placed ones.
    """

    nodes: tuple[LayoutNode, ...]
    boundaries: tuple[LayoutBoundary, ...] = ()
    edges: tuple[LayoutEdge, ...] = ()
    grouped: bool = False
    beside: tuple[str, ...] | None = None


def growing_gap(edge: LayoutEdge, nodes: Mapping[str, LayoutNode]) -> tuple[str, Axis] | None:
    """The end placed against the other with a gap that grows, and the axis of that gap."""
    for id, other in ((edge.source, edge.target), (edge.target, edge.source)):
        if id not in nodes:
            continue
        for constraint in (nodes[id].x, nodes[id].y):
            if (
                isinstance(constraint, DirectionalConstraint)
                and constraint.grows
                and constraint.target == other
            ):
                return id, constraint.axis
    return None
