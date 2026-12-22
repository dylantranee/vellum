"""Use case: compile Vellum source text to SVG."""

from __future__ import annotations

from dataclasses import dataclass, replace

from vellum.application.dto import (
    CompileResult,
    DiagramError,
    DiagramNote,
    DiagramSummary,
    DiagramWarning,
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
from vellum.domain.model.values import ElementId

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
        if outcome.scene is None:
            return CompileResult(svg=None, errors=outcome.errors, notes=outcome.notes)
        return CompileResult(
            svg=self._renderer.render(outcome.scene),
            warnings=outcome.warnings,
            summary=outcome.summary,
        )


@dataclass(frozen=True)
class LayoutOutcome:
    """A laid-out scene, its warnings and the model's summary, or the errors
    that stopped layout and their notes."""

    scene: Scene | None
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    summary: DiagramSummary | None = None
    notes: tuple[DiagramNote, ...] = ()


def lay_out(parser: ModelSourceParser, text: TextLayout, source: str) -> LayoutOutcome:
    """Parse, size, place and route ``source``."""
    try:
        parsed = parser.parse(source)
    except SourceError as error:
        return LayoutOutcome(
            None,
            errors=tuple(sorted(error.errors, key=lambda e: (e.line, e.col))),
            notes=tuple(sorted(error.notes, key=lambda n: (n.line, n.col))),
        )
    problem = to_layout_problem(parsed.model.project(), text)
    try:
        placements = PlacementSolver().solve(problem)
    except LayoutError as error:
        return LayoutOutcome(None, errors=(_locate(error, parsed),))
    scene = _compose(problem, placements)
    routes = OrthogonalRouter(label_wrapper(text)).route(
        {n.id: n.rect for n in scene.nodes},
        problem.edges,
        boundaries=[b.rect for b in scene.boundaries],
    )
    scene = _fit_labels(replace(scene, edges=routes.routes))
    warnings = (*parsed.warnings, *(_place_warning(w, parsed) for w in routes.warnings))
    return LayoutOutcome(
        scene,
        tuple(sorted(warnings, key=lambda w: (w.line, w.col))),
        summary=DiagramSummary.of(parsed.model),
    )


def _place_warning(warning: RouteWarning, parsed: ParsedDiagram) -> DiagramWarning:
    """Map a route warning to the relationship its edge was made from."""
    if warning.edge >= len(parsed.relationship_spans):
        return DiagramWarning(warning.message, 0, 0)
    span = parsed.relationship_spans[warning.edge]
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
        SceneBoundary(b.id, shift(placements.boundaries[b.id]), b.color, b.text)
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
