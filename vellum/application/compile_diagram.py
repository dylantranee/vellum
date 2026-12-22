"""Use case: compile Vellum source text to SVG."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from vellum.application.dto import (
    CompileResult,
    DiagramError,
    DiagramNote,
    DiagramSummary,
    DiagramWarning,
    Drawing,
    ParsedDiagram,
    SourceError,
)
from vellum.application.snippets import snippet
from vellum.application.ports import ModelSourceParser, SceneRenderer, TextLayout
from vellum.application.translators import label_wrapper, to_layout_problem
from vellum.domain.layout.errors import LayoutError
from vellum.domain.layout.geometry import Rect
from vellum.domain.layout.metrics import LABEL_PADDING
from vellum.domain.layout.placement import PlacementSolver
from vellum.domain.layout.problem import LayoutProblem
from vellum.domain.layout.routing import OrthogonalRouter
from vellum.domain.layout.scene import (
    Placements,
    RouteWarning,
    Scene,
    SceneBoundary,
    SceneNode,
)
from vellum.domain.model.c4model import C4Model
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, ViewId, ViewKind

MARGIN = 40.0


class CompileDiagram:
    def __init__(
        self,
        parser: ModelSourceParser,
        text_layout: TextLayout,
        renderer: SceneRenderer,
    ) -> None:
        self._parser = parser
        self._text = text_layout
        self._renderer = renderer

    def execute(self, source: str) -> CompileResult:
        outcome = lay_out(self._parser, self._text, source)
        return CompileResult(
            tuple(
                Drawing(v.key, v.label, self._renderer.render(v.scene), v.summary)
                for v in outcome.views
            ),
            warnings=outcome.warnings,
            errors=outcome.errors,
            notes=outcome.notes,
        )


@dataclass(frozen=True)
class LaidOutView:
    """One view's scene, ready to render, with its drawing's key, label and summary."""

    key: str
    label: str
    scene: Scene
    summary: DiagramSummary


@dataclass(frozen=True)
class LayoutOutcome:
    """The laid-out views and their warnings, or the errors that stopped
    layout, in any view, and their notes."""

    views: tuple[LaidOutView, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    notes: tuple[DiagramNote, ...] = ()


def lay_out(parser: ModelSourceParser, text: TextLayout, source: str) -> LayoutOutcome:
    """Parse ``source``, then size, place and route each of its views."""
    try:
        parsed = parser.parse(source)
    except SourceError as error:
        return LayoutOutcome(
            errors=tuple(sorted(error.errors, key=lambda e: (e.line, e.col))),
            notes=tuple(sorted(error.notes, key=lambda n: (n.line, n.col))),
        )
    views: list[LaidOutView] = []
    warnings = list(parsed.warnings)
    errors: list[DiagramError] = []
    labels = _labels(parsed.model)
    for view in parsed.model.views:
        projection = parsed.model.project(view.id)
        try:
            scene, route_warnings = _lay_out_view(projection, text)
        except LayoutError as error:
            errors.append(_locate(error, parsed))
            continue
        warnings.extend(_place_warning(w, projection, parsed) for w in route_warnings)
        views.append(
            LaidOutView(drawing_key(view.id), labels[view.id], scene, DiagramSummary.of(projection))
        )
    if errors:
        return LayoutOutcome(errors=tuple(sorted(errors, key=lambda e: (e.line, e.col))))
    return LayoutOutcome(tuple(views), tuple(sorted(warnings, key=lambda w: (w.line, w.col))))


def drawing_key(view: ViewId | None) -> str:
    """"context-mangahub", "landscape", or "diagram" for the implicit view."""
    if view is None:
        return "diagram"
    return view.kind.value if view.scope is None else f"{view.kind.value}-{view.scope}"


def _labels(model: C4Model) -> dict[ViewId | None, str]:
    """Each view's tab: its kind, or the container's name for its components.
    Two that would be equal add the name of the system they are about."""
    labels = {view.id: _label(view.id, model) for view in model.views}
    shared = Counter(labels.values())
    for id, label in labels.items():
        if id is None or id.scope is None or shared[label] == 1:
            continue
        system = model.ancestors(id.scope) if id.kind is ViewKind.COMPONENTS else (id.scope,)
        if system:
            labels[id] = f"{label} - {model.element(system[0]).name}"
    return labels


def _label(view: ViewId | None, model: C4Model) -> str:
    if view is None:
        return ""
    if view.kind is ViewKind.COMPONENTS:
        return model.element(view.scope).name.value
    return view.kind.value.capitalize()


def _lay_out_view(
    projection: Projection, text: TextLayout
) -> tuple[Scene, tuple[RouteWarning, ...]]:
    """Raises ``LayoutError`` when the view's boxes cannot be placed."""
    problem = to_layout_problem(projection, text)
    scene = _compose(problem, PlacementSolver().solve(problem))
    routes = OrthogonalRouter(label_wrapper(text)).route(
        {n.id: n.rect for n in scene.nodes},
        problem.edges,
        boundaries=[b.rect for b in scene.boundaries],
    )
    return _fit_labels(replace(scene, edges=routes.routes)), routes.warnings


def _place_warning(
    warning: RouteWarning, projection: Projection, parsed: ParsedDiagram
) -> DiagramWarning:
    """Map a route warning to the relationship its edge was made from."""
    index = projection.arrows[warning.edge].relationship
    if index >= len(parsed.relationship_spans):
        return DiagramWarning(warning.message, 0, 0)
    span = parsed.relationship_spans[index]
    col = span.col + 1
    return DiagramWarning(
        warning.message,
        span.line,
        col,
        span.length,
        snippet(parsed.source, span.line, col, span.length),
    )


def _locate(error: LayoutError, parsed: ParsedDiagram) -> DiagramError:
    """Map a layout error to the declaration of the element that caused it."""
    for id in (error.at, *error.element_ids):
        span = parsed.spans.get(ElementId(id))
        if span is not None:
            col = span.col + 1
            return DiagramError(
                str(error),
                span.line,
                col,
                snippet(parsed.source, span.line, col, span.length),
                length=span.length,
            )
    return DiagramError(str(error), 1, 1)


def _compose(problem: LayoutProblem, placements: Placements) -> Scene:
    rects = list(placements.nodes.values()) + list(placements.boundaries.values())
    min_x = min((r.left for r in rects), default=0.0)
    min_y = min((r.top for r in rects), default=0.0)
    max_x = max((r.right for r in rects), default=0.0)
    max_y = max((r.bottom for r in rects), default=0.0)
    dx, dy = MARGIN - min_x, MARGIN - min_y

    def shift(r: Rect) -> Rect:
        return Rect(r.x + dx, r.y + dy, r.w, r.h)

    nodes = tuple(
        SceneNode(n.id, n.kind, n.shape, shift(placements.nodes[n.id]), n.color, n.text)
        for n in problem.nodes
    )
    boundaries = tuple(
        SceneBoundary(b.id, shift(placements.boundaries[b.id]), b.color, b.text, b.kind)
        for b in problem.boundaries
        if b.id in placements.boundaries
    )
    return Scene(
        width=max_x - min_x + 2 * MARGIN,
        height=max_y - min_y + 2 * MARGIN,
        nodes=nodes,
        boundaries=boundaries,
    )


def _fit_labels(scene: Scene) -> Scene:
    """Grow the canvas so every label background fits inside the margin."""
    width, height = scene.width, scene.height
    for route in scene.edges:
        if route.label is not None:
            r = route.label.rect
            width = max(width, r.right + LABEL_PADDING + MARGIN)
            height = max(height, r.bottom + LABEL_PADDING + MARGIN)
    return replace(scene, width=width, height=height)
