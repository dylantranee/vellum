"""Value objects of the C4 model (ubiquitous language)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True, order=True)
class ElementId:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Name:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Description:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Technology:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Color:
    """A hex color such as ``#2f62b8``."""

    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Length:
    """A distance in diagram units (px)."""

    value: float


class ElementKind(Enum):
    PERSON = "person"
    SYSTEM = "system"
    CONTAINER = "container"


class ContainerShape(Enum):
    BOX = "box"
    TERMINAL = "terminal"
    BROWSER = "browser"
    DATABASE = "database"


class Side(Enum):
    TOP = "top"
    BOTTOM = "bottom"
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True)
class Theme:
    """Styling applied to every element of one kind (inline color= overrides)."""

    kind: ElementKind
    color: Color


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
class Directional:
    """Place an element on one side of ``target`` with ``gap`` between them."""

    direction: Direction
    target: ElementId
    gap: Length

    @property
    def axis(self) -> Axis:
        return self.direction.axis


@dataclass(frozen=True)
class Aligned:
    """Align one edge (or the center) of an element with ``target``."""

    alignment: Alignment
    target: ElementId

    @property
    def axis(self) -> Axis:
        return self.alignment.axis


@dataclass(frozen=True)
class Absolute:
    """Pin an element's coordinate on ``axis`` to ``value``."""

    axis: Axis
    value: Length


AxisPlacement = Directional | Aligned | Absolute


@dataclass(frozen=True)
class Placement:
    """At most one constraint per axis."""

    x: AxisPlacement | None = None
    y: AxisPlacement | None = None
