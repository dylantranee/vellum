"""Input to layout: sized nodes, their relative constraints, boundaries and edges.

The layout context is independent of the C4 model: ids are plain strings and
text arrives already wrapped and measured (the layout never measures text).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import Enum

from vellum.domain.layout.geometry import Side, Size


@dataclass(frozen=True)
class TextLine:
    """One rendered line. ``baseline`` is measured from the top of its block.

    ``role`` is one of: "name", "meta", "desc", "label".
    """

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
    direction: Direction
    target: str
    gap: float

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
    """A sized node. ``kind`` is "person" | "system" | "container" | "component";
    ``shape`` is "person" | "box" | "terminal" | "browser" | "database" | "component".

    ``column`` is where the node goes when it has no constraint: a stack at that
    position, left to right from 0, centred on the stack of column 1 and level with
    the other columns that hold as many. It moves
    down there when a placed node has its spot. A node placed only by its height
    stays there too. With None it goes in the row.
    Either every node of a problem has a column or none has.

    ``color`` and ``text`` pass through layout untouched into the ``Scene``.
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
    """A boundary around ``members`` (node ids) and around every boundary whose
    ``parent`` is this one's id; a nested boundary's members are listed only on it.

    ``kind`` is the word for it in errors, "system", "container" or "group". The
    id of a group is its name in quotes, which no other id can be.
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
    """``grouped`` governs the row of nodes with neither a constraint nor a
    column. With it the row keeps each boundary's members together and leaves
    80 px per boundary line crossed, and once some nodes are placed, those that
    nothing is placed against go below all the placed ones. Without it the row
    is every such node in order, from the origin.

    ``beside`` are the nodes that stand in a column left of the row when no node is
    placed, with the row level with the first of them; None keeps them in the row.
    """

    nodes: tuple[LayoutNode, ...]
    boundaries: tuple[LayoutBoundary, ...] = ()
    edges: tuple[LayoutEdge, ...] = ()
    grouped: bool = False
    beside: tuple[str, ...] | None = None
