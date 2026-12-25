"""The model and layout report ids only; this finds their place in the source."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import replace

from vellum.application.dto import DiagramError, DiagramWarning, ParsedDiagram, SourceSpan, ViewSpans
from vellum.application.snippets import snippet
from vellum.domain.layout.errors import LayoutError
from vellum.domain.layout.scene import RouteWarning
from vellum.domain.model.errors import HiddenInView, NoSuchArrow, ViewMistake
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, ViewId, ViewKind


def layout_error(error: LayoutError, view: ViewId | None, parsed: ParsedDiagram) -> DiagramError:
    hint = "use a larger gap, or leave gap= out" if error.short_gap else None
    return replace(_layout_error(error, view, parsed), hint=hint)


def _layout_error(error: LayoutError, view: ViewId | None, parsed: ParsedDiagram) -> DiagramError:
    spans = parsed.view_spans.get(view)
    inside = parsed.inside_spans.get(view)
    if inside is not None and ElementId(error.at) in inside.placed:
        if spans is None or ElementId(error.at) not in spans.placed:
            return _error(str(error), inside.placed[ElementId(error.at)], parsed)
    if spans is not None and (
        ElementId(error.at) in spans.placed or not _placed_outside(error.at, parsed)
    ):
        return _error(str(error), spans.placed.get(ElementId(error.at), spans.scope), parsed)
    for id in (error.at, *error.element_ids):
        span = parsed.spans.get(ElementId(id))
        if span is not None:
            return _error(str(error), span, parsed)
    return DiagramError(str(error), 1, 1)


def _placed_outside(id: str, parsed: ParsedDiagram) -> bool:
    return bool(parsed.model.placement_of(ElementId(id)).axes)


def too_many_arrows(
    projections: Sequence[Projection], limit: int, parsed: ParsedDiagram
) -> DiagramError:
    left = limit
    for projection in projections:
        if len(projection.arrows) > left:
            break
        left -= len(projection.arrows)
    if projection.view not in parsed.view_spans:
        span = parsed.relationship_spans[projection.arrows[left].relationship]
    else:
        span = parsed.view_spans[projection.view].scope
    drawn = sum(len(p.arrows) for p in projections)
    message = f"this file draws {drawn} arrows; the limit is {limit}"
    return replace(_error(message, span, parsed), hint="split it into smaller files")


def view_mistake(mistake: ViewMistake, parsed: ParsedDiagram) -> DiagramWarning:
    """The view is drawn without the line."""
    spans = parsed.view_spans[mistake.view]
    message = str(mistake)
    if isinstance(mistake, NoSuchArrow):
        span = spans.sides[(mistake.source, mistake.target)]
    else:
        named = [span for id, span in spans.references if id == mistake.element_id]
        # When a hidden element is named on another line, that line is wrong.
        others = [span for span in named if span != spans.hidden.get(mistake.element_id)]
        span = (others or named)[0]
        if isinstance(mistake, HiddenInView):
            message = f"{message} on line {spans.hidden[mistake.element_id].line}"
    return _warning(message, span, parsed)


def inside_mistakes(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """The drawing is made without the line."""
    for mistake in parsed.model.check_inside():
        references = parsed.inside_spans[mistake.view].references
        span = next(span for id, span in references if id == mistake.element_id)
        yield _warning(str(mistake), span, parsed)


def idle_placement_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    for id, target in parsed.model.idle_placements():
        message = f"'{id}' is placed against '{target}', but no drawing shows both"
        yield _warning(message, parsed.target_spans[id, target], parsed)


def route_warning(
    warning: RouteWarning, projection: Projection, parsed: ParsedDiagram
) -> DiagramWarning:
    arrow = projection.arrows[warning.edge]
    message = warning.message
    if len(parsed.model.views) > 1:
        message = f"{message} in view {projection.view}"
    if warning.node is not None:
        id = ElementId(warning.node)
        placed = {**parsed.spans, **_inside_placed(projection, parsed), **_view_spans(projection, parsed).placed}
        if id in placed:
            return _warning(message, placed[id], parsed)
    span = _view_spans(projection, parsed).sides.get((arrow.source, arrow.target))
    if span is not None:
        return _warning(message, span, parsed)
    if arrow.relationship >= len(parsed.relationship_spans):
        return DiagramWarning(message, 0, 0)
    return _warning(message, parsed.relationship_spans[arrow.relationship], parsed)


def _view_spans(projection: Projection, parsed: ParsedDiagram) -> ViewSpans:
    return parsed.view_spans.get(projection.view, ViewSpans(SourceSpan(0, 0)))


def _inside_placed(projection: Projection, parsed: ParsedDiagram) -> dict[ElementId, SourceSpan]:
    spans = parsed.inside_spans.get(projection.view)
    return spans.placed if spans is not None else {}


def gap_warnings(projection: Projection, parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    drawn = {frozenset((a.source, a.target)): a for a in reversed(projection.arrows)}
    own = _view_spans(projection, parsed).placed
    inside = _inside_placed(projection, parsed)
    outside = [
        *(g for g in parsed.zero_gaps.get(None, ()) if g.element not in {*own, *inside}),
        *(g for g in parsed.inside_gaps.get(projection.view, ()) if g.element not in own),
    ]
    written = parsed.zero_gaps.get(projection.view, ()) if projection.view is not None else ()
    for gap in (*outside, *written):
        arrow = drawn.get(frozenset((gap.element, gap.target)))
        if arrow is not None:
            message = f"no room for the arrow {arrow.source} -> {arrow.target}"
            yield _warning(message, gap.span, parsed)


def empty_view_warnings(projection: Projection, parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    view = projection.view
    if view is None or not view.kind.draws_boundary:
        return
    member = "containers" if view.kind is ViewKind.CONTAINERS else "components"
    if not any(view.scope in parsed.model.ancestors(e.id) for e in parsed.model.elements):
        yield _warning(f"'{view.scope}' has no {member}", parsed.view_spans[view].scope, parsed)


def undrawn_component_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    model = parsed.model
    drawn = {view.id.scope for view in model.views if view.id and view.id.kind is ViewKind.COMPONENTS}
    for container in dict.fromkeys(component.container for component in model.components):
        if container not in drawn:
            message = (
                f"the components of '{container}' are not drawn;"
                f" add view {ViewKind.COMPONENTS.value} {container}"
            )
            yield _warning(message, parsed.spans[container], parsed)


def undrawn_container_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """Only past the limit on views is one not made."""
    model = parsed.model
    drawn = {view.id.scope for view in model.views if view.id and view.id.kind is ViewKind.CONTAINERS}
    for system in dict.fromkeys(c.system for c in model.containers if c.system is not None):
        if system not in drawn:
            message = (
                f"the containers of '{system}' are not drawn;"
                f" add view {ViewKind.CONTAINERS.value} {system}"
            )
            yield _warning(message, parsed.spans[system], parsed)


def undrawn_arrow_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """One for each system that no view draws the arrows of, at the first. An arrow lost
    because the containers or components at its end are not drawn has their warning."""
    model = parsed.model
    systems = {system.id for system in model.systems}
    warned: set[ElementId] = set()
    for index in model.undrawn_arrows():
        arrow = model.relationships[index]
        joined = [end for end in (arrow.source, arrow.target) if end in systems]
        if not joined or warned & set(joined):
            continue
        inside = {c.system for c in model.containers}
        system = next((id for id in joined if id in inside), joined[0])
        warned.add(system)
        message = (
            f"arrows that join '{system}' itself are not drawn;"
            f" add view {ViewKind.CONTEXT.value} {system}"
        )
        yield _warning(message, parsed.relationship_spans[index], parsed)


def group_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    model = parsed.model
    drawn = any(view.id and view.id.kind is ViewKind.LANDSCAPE for view in model.views)
    used = {element.group for element in (*model.persons, *model.systems)}
    for name in model.groups:
        if name not in used:
            message = f'group "{name}" has no people or systems'
        elif not drawn:
            message = f'group "{name}" is not drawn; add view {ViewKind.LANDSCAPE.value}'
        else:
            continue
        yield _warning(message, parsed.group_spans[name], parsed)


def _error(message: str, span: SourceSpan, parsed: ParsedDiagram) -> DiagramError:
    return DiagramError(
        message, span.line, span.col + 1, _snippet(span, parsed), length=span.length
    )


def _warning(message: str, span: SourceSpan, parsed: ParsedDiagram) -> DiagramWarning:
    return DiagramWarning(
        message, span.line, span.col + 1, span.length, _snippet(span, parsed)
    )


def _snippet(span: SourceSpan, parsed: ParsedDiagram) -> str:
    return snippet(parsed.source, span.line, span.col + 1, span.length)
