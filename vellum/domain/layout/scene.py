"""Output of layout and input to rendering: everything positioned, nothing to decide."""

from __future__ import annotations

from dataclasses import dataclass

from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.problem import Axis, TextBlock


@dataclass(frozen=True)
class Placements:
    """Result of ``PlacementSolver.solve``: top-left rects by id."""

    nodes: dict[str, Rect]
    boundaries: dict[str, Rect]


@dataclass(frozen=True)
class PlacedLabel:
    rect: Rect
    text: TextBlock


@dataclass(frozen=True)
class Route:
    """An orthogonal polyline from ``source`` to ``target`` (first/last point on
    the node borders)."""

    source: str
    target: str
    points: tuple[Point, ...]
    label: PlacedLabel | None = None

    @property
    def bends(self) -> int:
        return max(len(self.points) - 2, 0)


@dataclass(frozen=True)
class RouteWarning:
    """A drawing problem with the route of the edge at index ``edge``, or with the
    placement of ``node`` that it follows from."""

    message: str
    edge: int
    node: str | None = None


@dataclass(frozen=True)
class Push:
    """Room that the label of the edge at index ``edge`` lacks: everything that
    starts at or after ``at`` on ``axis`` has to move ``by`` further along it."""

    axis: Axis
    at: float
    by: float
    edge: int


@dataclass(frozen=True)
class Routes:
    """Result of ``OrthogonalRouter.route``; ``routes`` follows the edge order."""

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


@dataclass(frozen=True)
class Scene:
    width: float
    height: float
    nodes: tuple[SceneNode, ...]
    boundaries: tuple[SceneBoundary, ...] = ()
    edges: tuple[Route, ...] = ()
