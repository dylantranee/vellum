"""Output of layout and input to rendering: everything positioned, nothing to decide."""

from __future__ import annotations

from dataclasses import dataclass

from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.metrics import BOUNDARY_LABEL_INSET
from vellum.domain.layout.problem import Axis, TextBlock


@dataclass(frozen=True)
class Placements:
    nodes: dict[str, Rect]
    boundaries: dict[str, Rect]


@dataclass(frozen=True)
class PlacedLabel:
    rect: Rect
    text: TextBlock


@dataclass(frozen=True)
class Jump:
    """Where a level part of an arrow hops over one or more upright ones."""

    left: float
    right: float
    y: float


@dataclass(frozen=True)
class Route:
    """The first and last point are on the node borders. ``jumps`` come in the order of the
    points."""

    source: str
    target: str
    points: tuple[Point, ...]
    label: PlacedLabel | None = None
    jumps: tuple[Jump, ...] = ()

    @property
    def bends(self) -> int:
        return max(len(self.points) - 2, 0)


@dataclass(frozen=True)
class RouteWarning:
    """``edge`` is an index; ``node`` is the one whose placement causes the problem."""

    message: str
    edge: int
    node: str | None = None


@dataclass(frozen=True)
class Push:
    """Everything that starts at or after ``at`` on ``axis`` has to move ``by`` to make room
    for the label of the edge at index ``edge``."""

    axis: Axis
    at: float
    by: float
    edge: int


@dataclass(frozen=True)
class Routes:
    """``routes`` follows the edge order."""

    routes: tuple[Route, ...]
    warnings: tuple[RouteWarning, ...] = ()
    pushes: tuple[Push, ...] = ()


@dataclass(frozen=True)
class SceneNode:
    id: str
    kind: str
    shape: str
    rect: Rect
    color: str
    text: TextBlock


@dataclass(frozen=True)
class SceneBoundary:
    id: str
    rect: Rect
    color: str
    text: TextBlock
    kind: str = "system"

    @property
    def name_rect(self) -> Rect:
        size = self.text.size
        return Rect(
            self.rect.x + BOUNDARY_LABEL_INSET,
            self.rect.bottom - BOUNDARY_LABEL_INSET - size.h,
            size.w,
            size.h,
        )


@dataclass(frozen=True)
class Scene:
    width: float
    height: float
    nodes: tuple[SceneNode, ...]
    boundaries: tuple[SceneBoundary, ...] = ()
    edges: tuple[Route, ...] = ()
