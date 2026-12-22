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
    """In diagram units (px)."""

    value: float


class ElementKind(Enum):
    PERSON = "person"
    SYSTEM = "system"
    CONTAINER = "container"
    COMPONENT = "component"


class ViewKind(Enum):
    LANDSCAPE = "landscape"
    CONTEXT = "context"
    CONTAINERS = "containers"
    COMPONENTS = "components"

    @property
    def scope_kind(self) -> ElementKind | None:
        return {
            ViewKind.LANDSCAPE: None,
            ViewKind.CONTEXT: ElementKind.SYSTEM,
            ViewKind.CONTAINERS: ElementKind.SYSTEM,
            ViewKind.COMPONENTS: ElementKind.CONTAINER,
        }[self]

    @property
    def draws_boundary(self) -> bool:
        """Whether the scope is drawn as a boundary, not as a box."""
        return self in (ViewKind.CONTAINERS, ViewKind.COMPONENTS)


@dataclass(frozen=True)
class ViewId:
    kind: ViewKind
    scope: ElementId | None = None

    def __str__(self) -> str:
        return self.kind.value if self.scope is None else f"{self.kind.value} {self.scope}"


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
class ArrowSides:
    from_side: Side | None = None
    to_side: Side | None = None


@dataclass(frozen=True)
class Theme:
    """An inline ``color=`` overrides it."""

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
    direction: Direction
    target: ElementId
    gap: Length

    @property
    def axis(self) -> Axis:
        return self.direction.axis


@dataclass(frozen=True)
class Aligned:
    alignment: Alignment
    target: ElementId

    @property
    def axis(self) -> Axis:
        return self.alignment.axis


@dataclass(frozen=True)
class Absolute:
    axis: Axis
    value: Length


AxisPlacement = Directional | Aligned | Absolute


@dataclass(frozen=True)
class Placement:
    x: AxisPlacement | None = None
    y: AxisPlacement | None = None

    @property
    def targets(self) -> tuple[ElementId, ...]:
        return tuple(p.target for p in (self.x, self.y) if isinstance(p, Directional | Aligned))
