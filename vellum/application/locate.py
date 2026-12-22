"""Maps what the model and layout report, which carries ids only, to its place in
the source."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import replace

from vellum.application.dto import DiagramError, DiagramWarning, ParsedDiagram, SourceSpan
from vellum.application.snippets import snippet
from vellum.domain.layout.errors import LayoutError
from vellum.domain.layout.scene import RouteWarning
from vellum.domain.model.errors import NoSuchArrow, NotInView
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, ViewId, ViewKind


def layout_error(error: LayoutError, view: ViewId | None, parsed: ParsedDiagram) -> DiagramError:
    """At the first line that places the element in ``view``, else at the view's
    scope. With no view, at the element's declaration."""
    if view is not None:
        spans = parsed.view_spans[view]
        return _error(str(error), spans.placed.get(ElementId(error.at), spans.scope), parsed)
    for id in (error.at, *error.element_ids):
        span = parsed.spans.get(ElementId(id))
        if span is not None:
            return _error(str(error), span, parsed)
    return DiagramError(str(error), 1, 1)


def too_many_arrows(
    projections: Sequence[Projection], limit: int, parsed: ParsedDiagram
) -> DiagramError:
    """At the scope of the view that passes ``limit``. With no view, at the arrow that does."""
    left = limit
    for projection in projections:
        if len(projection.arrows) > left:
            break
        left -= len(projection.arrows)
    if projection.view is None:
        span = parsed.relationship_spans[projection.arrows[left].relationship]
    else:
        span = parsed.view_spans[projection.view].scope
    drawn = sum(len(p.arrows) for p in projections)
    message = f"this file draws {drawn} arrows; the limit is {limit}"
    return replace(_error(message, span, parsed), hint="split it into smaller files")


def view_mistake(mistake: NotInView | NoSuchArrow, parsed: ParsedDiagram) -> DiagramError:
    spans = parsed.view_spans[mistake.view]
    if isinstance(mistake, NoSuchArrow):
        span = spans.sides[(mistake.source, mistake.target)]
    else:
        named = [span for id, span in spans.references if id == mistake.element_id]
        # When a hidden element is named on another line, that line is wrong.
        others = [span for span in named if span != spans.hidden.get(mistake.element_id)]
        span = (others or named)[0]
    return _error(str(mistake), span, parsed)


def route_warning(
    warning: RouteWarning, projection: Projection, parsed: ParsedDiagram
) -> DiagramWarning:
    """At the line that places the warning's node, else at the view's side line for
    the arrow, else at the relationship it was made from."""
    arrow = projection.arrows[warning.edge]
    message = warning.message
    if len(parsed.model.views) > 1:
        message = f"{message} in view {projection.view}"
    if warning.node is not None:
        id = ElementId(warning.node)
        placed = parsed.spans if projection.view is None else parsed.view_spans[projection.view].placed
        if id in placed:
            return _warning(message, placed[id], parsed)
    if projection.view is not None:
        span = parsed.view_spans[projection.view].sides.get((arrow.source, arrow.target))
        if span is not None:
            return _warning(message, span, parsed)
    if arrow.relationship >= len(parsed.relationship_spans):
        return DiagramWarning(message, 0, 0)
    return _warning(message, parsed.relationship_spans[arrow.relationship], parsed)


def gap_warnings(projection: Projection, parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """One at each zero gap between two boxes that an arrow of the view joins."""
    drawn = {frozenset((a.source, a.target)): a for a in reversed(projection.arrows)}
    for gap in parsed.zero_gaps.get(projection.view, ()):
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
    """One at each container whose components have no view."""
    model = parsed.model
    drawn = {view.id.scope for view in model.views if view.id and view.id.kind is ViewKind.COMPONENTS}
    for container in dict.fromkeys(component.container for component in model.components):
        if container not in drawn:
            message = (
                f"the components of '{container}' are not drawn;"
                f" add view {ViewKind.COMPONENTS.value} {container}"
            )
            yield _warning(message, parsed.spans[container], parsed)


def group_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """One at each group that is empty or that no view draws."""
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
