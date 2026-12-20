"""Use case: compile vd source text to SVG."""

from __future__ import annotations

from collections.abc import Sequence

from vd.application.dto import CompileResult, ParsedDiagram, SourceError, VDError
from vd.application.ports import ModelSourceParser, SceneRenderer, TextLayout
from vd.application.translators import to_layout_problem
from vd.domain.layout.errors import LayoutError
from vd.domain.layout.geometry import Rect
from vd.domain.layout.placement import PlacementSolver
from vd.domain.layout.problem import LayoutProblem, TextBlock
from vd.domain.layout.routing import OrthogonalRouter
from vd.domain.layout.scene import Placements, Routes, Scene, SceneBoundary, SceneNode
from vd.domain.model.values import ElementId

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
        try:
            parsed = self._parser.parse(source)
        except SourceError as error:
            return CompileResult(svg=None, errors=error.errors)
        problem = to_layout_problem(parsed.model, self._text)
        try:
            placements = PlacementSolver().solve(problem)
        except LayoutError as error:
            return CompileResult(svg=None, errors=(_locate(error, parsed),))
        routes = OrthogonalRouter(self._wrap_label).route(placements.nodes, problem.edges)
        scene = _compose(problem, placements, routes)
        return CompileResult(svg=self._renderer.render(scene), warnings=routes.warnings)

    def _wrap_label(self, paragraphs: Sequence[str], max_width: float) -> TextBlock:
        raise NotImplementedError


def _locate(error: LayoutError, parsed: ParsedDiagram) -> VDError:
    """Map a layout error to the declaration of the first element it names."""
    for id in error.element_ids:
        span = parsed.spans.get(ElementId(id))
        if span is not None:
            return VDError(str(error), span.line, span.col + 1)
    return VDError(str(error), 1, 1)


def _compose(problem: LayoutProblem, placements: Placements, routes: Routes) -> Scene:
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
