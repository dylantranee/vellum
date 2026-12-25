from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace

from vellum.application import locate
from vellum.application.dto import (
    CompileResult,
    DiagramError,
    DiagramNote,
    DiagramSummary,
    DiagramWarning,
    Drawing,
    SourceError,
)
from vellum.application.ports import ModelSourceParser, SceneRenderer, TextLayout
from vellum.application.translators import label_wrapper, to_layout_problem
from vellum.domain.layout.errors import LayoutError
from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.metrics import LABEL_PADDING
from vellum.domain.layout.placement import PlacementSolver, grown_together
from vellum.domain.layout.problem import Axis, DirectionalConstraint, LayoutProblem, growing_gap
from vellum.domain.layout.routing import OrthogonalRouter
from vellum.domain.layout.scene import (
    Jump,
    Placements,
    Push,
    Route,
    RouteWarning,
    Scene,
    SceneBoundary,
    SceneNode,
)
from vellum.domain.model.c4model import C4Model
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ViewId, ViewKind

MARGIN = 40.0
ARROW_MARGIN = 20.0
# Routing takes most of a compile's time and nothing can stop it once it runs.
MAX_ARROWS = 5000
# How often a drawing may be spread and routed again to make room for labels.
MAX_SPREADS = 2
# How often the gaps that are not written may grow before that.
MAX_WIDENINGS = 2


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
    key: str
    label: str
    scene: Scene
    summary: DiagramSummary


@dataclass(frozen=True)
class LayoutOutcome:
    """An error in any view leaves ``views`` empty."""

    views: tuple[LaidOutView, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    notes: tuple[DiagramNote, ...] = ()


def lay_out(parser: ModelSourceParser, text: TextLayout, source: str) -> LayoutOutcome:
    try:
        parsed = parser.parse(source)
    except SourceError as error:
        return LayoutOutcome(
            errors=tuple(sorted(error.errors, key=lambda e: (e.line, e.col))),
            notes=tuple(sorted(error.notes, key=lambda n: (n.line, n.col))),
        )
    views: list[LaidOutView] = []
    warnings = [
        *parsed.warnings,
        *locate.undrawn_container_warnings(parsed),
        *locate.undrawn_component_warnings(parsed),
        *locate.undrawn_arrow_warnings(parsed),
        *locate.idle_placement_warnings(parsed),
        *locate.inside_mistakes(parsed),
        *locate.group_warnings(parsed),
    ]
    errors: list[DiagramError] = []
    labels = _labels(parsed.model)
    projections: list[Projection] = []
    for view in parsed.model.views:
        mistakes = parsed.model.check_view(view.id) if view.id is not None else ()
        warnings.extend(locate.view_mistake(m, parsed) for m in mistakes)
        projections.append(parsed.model.project(view.id))
    if sum(len(p.arrows) for p in projections) > MAX_ARROWS:
        errors.append(locate.too_many_arrows(projections, MAX_ARROWS, parsed))
        projections = []
    for projection in projections:
        try:
            scene, route_warnings = _lay_out_view(projection, text)
        except LayoutError as error:
            errors.append(locate.layout_error(error, projection.view, parsed))
            continue
        warnings.extend(locate.empty_view_warnings(projection, parsed))
        warnings.extend(locate.gap_warnings(projection, parsed))
        # With nothing placed yet, every one of these would have that one cause.
        if any(box.placement.axes for box in projection.boxes):
            warnings.extend(locate.route_warning(w, projection, parsed) for w in route_warnings)
        views.append(
            LaidOutView(
                drawing_key(projection.view),
                labels[projection.view],
                scene,
                DiagramSummary.of(projection),
            )
        )
    if errors:
        # What is placed outside the views may go wrong the same way in several.
        errors = list(dict.fromkeys(errors))
        return LayoutOutcome(errors=tuple(sorted(errors, key=lambda e: (e.line, e.col))))
    warnings = list(dict.fromkeys(warnings))
    return LayoutOutcome(tuple(views), tuple(sorted(warnings, key=lambda w: (w.line, w.col))))


def drawing_key(view: ViewId | None) -> str:
    if view is None:
        return "diagram"
    return view.kind.value if view.scope is None else f"{view.kind.value}-{view.scope}"


def _labels(model: C4Model) -> dict[ViewId | None, str]:
    """Equal ones add the name of their system; those still equal, the id of their scope."""
    kinds = {view.id: _label(view.id, model) for view in model.views}
    labels = dict(kinds)
    for id in _shared(kinds):
        system = model.ancestors(id.scope) if id.kind is ViewKind.COMPONENTS else (id.scope,)
        if system:
            labels[id] = f"{kinds[id]} - {model.element(system[0]).name}"
    for id in _shared(labels):
        labels[id] = f"{kinds[id]} - {id.scope}"
    return labels


def _shared(labels: dict[ViewId | None, str]) -> list[ViewId]:
    uses = Counter(labels.values())
    return [id for id, label in labels.items() if id and id.scope and uses[label] > 1]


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
    solver, router = PlacementSolver(), OrthogonalRouter(label_wrapper(text))
    problem = solver.drawable(to_layout_problem(projection, text))
    placements = solver.solve(problem)
    grown: dict[int, float] = {}
    widenings, left = MAX_WIDENINGS, MAX_SPREADS
    while True:
        scene = _compose(problem, placements)
        routes = router.route(
            {n.id: n.rect for n in scene.nodes},
            problem.edges,
            boundaries=[b.rect for b in scene.boundaries],
            nodes=problem.nodes,
            names={b.id: b.name_rect for b in scene.boundaries},
        )
        if not routes.pushes or not left:
            break
        if widenings:
            widenings -= 1
            wider = solver.levelled(_widened(problem, routes.pushes))
            try:
                placements = solver.solve(wider)
            except LayoutError:
                widenings = 0
            else:
                if wider != problem:
                    problem = wider
                    continue
        left -= 1
        pushes = _largest(routes.pushes)
        for push in pushes:
            grown[push.edge] = grown.get(push.edge, 0.0) + push.by
        placements = solver.spread(problem, _placements(scene), pushes)
    warnings = (*_grown_warnings(problem, grown), *routes.warnings)
    return _fit_arrows(replace(scene, edges=routes.routes)), warnings


def _placements(scene: Scene) -> Placements:
    return Placements(
        {n.id: n.rect for n in scene.nodes}, {b.id: b.rect for b in scene.boundaries}
    )


def _widened(problem: LayoutProblem, pushes: Sequence[Push]) -> LayoutProblem:
    """With each growing gap larger by the most that an arrow across it needs."""
    nodes = {n.id: n for n in problem.nodes}
    extra: dict[tuple[str, Axis], float] = {}
    for push in pushes:
        key = growing_gap(problem.edges[push.edge], nodes)
        if key is not None and key[1] is push.axis:
            extra[key] = max(extra.get(key, 0.0), push.by)
    for (id, axis), by in grown_together(problem, extra).items():
        constraint = getattr(nodes[id], axis.value)
        wider = replace(constraint, gap=constraint.gap + by)
        nodes[id] = replace(nodes[id], **{axis.value: wider})
    return replace(problem, nodes=tuple(nodes.values()))


def _largest(pushes: Sequence[Push]) -> list[Push]:
    """The arrows across a line share its room, so one push for each is enough."""
    largest: dict[tuple[Axis, float], Push] = {}
    for push in pushes:
        key = (push.axis, push.at)
        if key not in largest or push.by > largest[key].by:
            largest[key] = push
    return list(largest.values())


def _grown_warnings(problem: LayoutProblem, grown: dict[int, float]) -> Iterator[RouteWarning]:
    nodes = {n.id: n for n in problem.nodes}
    for index, by in grown.items():
        edge = problem.edges[index]
        arrow = f"{edge.source} -> {edge.target}"
        ends = (nodes[edge.source], nodes[edge.target])
        gaps = [
            (node.id, constraint.gap)
            for node, other in (ends, ends[::-1])
            for constraint in (node.x, node.y)
            if isinstance(constraint, DirectionalConstraint)
            and constraint.target == other.id
            and not constraint.grows
        ]
        if gaps:
            (node, gap), *_ = gaps
            message = (
                f"gap={gap:g} is too small for the label of {arrow}; drawn as gap={gap + by:g}"
            )
            yield RouteWarning(message, index, node)
        elif any(node.x or node.y for node in ends):
            yield RouteWarning(f"made {by:g} px more room for the label of {arrow}", index)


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


def _fit_arrows(scene: Scene) -> Scene:
    """Large enough for the arrows, which may go around the outermost boxes, and their labels."""
    width, height, left, top = scene.width, scene.height, 0.0, 0.0
    for route in scene.edges:
        for point in route.points:
            left, top = min(left, point.x - ARROW_MARGIN), min(top, point.y - ARROW_MARGIN)
            width, height = max(width, point.x + ARROW_MARGIN), max(height, point.y + ARROW_MARGIN)
        if route.label is not None:
            r = route.label.rect
            left = min(left, r.left - LABEL_PADDING - ARROW_MARGIN)
            top = min(top, r.top - LABEL_PADDING - ARROW_MARGIN)
            width = max(width, r.right + LABEL_PADDING + MARGIN)
            height = max(height, r.bottom + LABEL_PADDING + MARGIN)
    if not (left or top):
        return replace(scene, width=width, height=height)
    dx, dy = -left, -top

    def moved(route: Route) -> Route:
        points = tuple(Point(p.x + dx, p.y + dy) for p in route.points)
        label = route.label and replace(route.label, rect=route.label.rect.moved(dx, dy))
        jumps = tuple(Jump(j.left + dx, j.right + dx, j.y + dy) for j in route.jumps)
        return replace(route, points=points, label=label, jumps=jumps)

    return Scene(
        width=width + dx,
        height=height + dy,
        nodes=tuple(replace(n, rect=n.rect.moved(dx, dy)) for n in scene.nodes),
        boundaries=tuple(replace(b, rect=b.rect.moved(dx, dy)) for b in scene.boundaries),
        edges=tuple(moved(route) for route in scene.edges),
    )
