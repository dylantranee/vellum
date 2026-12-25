from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from vellum.domain.model.invalid import EmptyText, LengthOutOfRange

MAX_LENGTH = 10000.0

# Dark enough to read as text on white (4.5:1), which the CSS colors of these names are not.
COLOR_NAMES = {
    "green": "#3b7a1e",
    "blue": "#2f62b8",
    "orange": "#b35900",
    "red": "#b8152f",
    "purple": "#7a3e9d",
    "teal": "#0b7285",
    "magenta": "#b0247a",
    "brown": "#7a5230",
    "grey": "#444444",
}
_COLOR_SPELLINGS = {"gray": "grey"}


@dataclass(frozen=True, order=True)
class ElementId:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Name:
    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise EmptyText("name")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Description:
    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise EmptyText("description")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Technology:
    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Color:
    value: str

    @classmethod
    def of(cls, text: str) -> Color:
        """The color with that name, else ``text`` as it is."""
        return cls(COLOR_NAMES.get(_COLOR_SPELLINGS.get(text, text), text))

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Length:
    """In px."""

    value: float

    def __post_init__(self) -> None:
        if not 0 <= self.value <= MAX_LENGTH:
            raise LengthOutOfRange(MAX_LENGTH)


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
    """``gap`` is None when it is not written."""

    direction: Direction
    target: ElementId
    gap: Length | None = None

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
    def axes(self) -> tuple[AxisPlacement, ...]:
        return tuple(p for p in (self.x, self.y) if p is not None)

    @property
    def targets(self) -> tuple[ElementId, ...]:
        return tuple(p.target for p in (self.x, self.y) if isinstance(p, Directional | Aligned))
