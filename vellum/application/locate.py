"""The model and layout report ids only; this finds their place in the source."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import replace

from vellum.application.dto import DiagramError, DiagramWarning, ParsedDiagram, SourceSpan
from vellum.application.snippets import snippet
from vellum.domain.layout.errors import LayoutError
from vellum.domain.layout.scene import RouteWarning
from vellum.domain.model.c4model import MAX_VIEWS
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, ViewId, ViewKind

_LIMIT = f"a file has at most {MAX_VIEWS} drawings"


def layout_error(error: LayoutError, view: ViewId | None, parsed: ParsedDiagram) -> DiagramError:
    hint = "use a larger gap, or leave gap= out" if error.short_gap else None
    return replace(_layout_error(error, view, parsed), hint=hint)


def _layout_error(error: LayoutError, view: ViewId | None, parsed: ParsedDiagram) -> DiagramError:
    inside = parsed.inside_spans.get(view)
    if inside is not None and ElementId(error.at) in inside.placed:
        return _error(str(error), inside.placed[ElementId(error.at)], parsed)
    for id in (error.at, *error.element_ids):
        span = parsed.spans.get(ElementId(id))
        if span is not None:
            return _error(str(error), span, parsed)
    return DiagramError(str(error), 1, 1)


def too_many_arrows(
    projections: Sequence[Projection], limit: int, parsed: ParsedDiagram
) -> DiagramError:
    left = limit
    for projection in projections:
        if len(projection.arrows) > left:
            break
        left -= len(projection.arrows)
    span = parsed.relationship_spans[projection.arrows[left].relationship]
    drawn = sum(len(p.arrows) for p in projections)
    message = f"this file draws {drawn} arrows; the limit is {limit}"
    return replace(_error(message, span, parsed), hint="split it into smaller files")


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
        placed = {**parsed.spans, **_inside_placed(projection, parsed)}
        if id in placed:
            return _warning(message, placed[id], parsed)
    if arrow.relationship >= len(parsed.relationship_spans):
        return DiagramWarning(message, 0, 0)
    return _warning(message, parsed.relationship_spans[arrow.relationship], parsed)


def _inside_placed(projection: Projection, parsed: ParsedDiagram) -> dict[ElementId, SourceSpan]:
    spans = parsed.inside_spans.get(projection.view)
    return spans.placed if spans is not None else {}


def gap_warnings(projection: Projection, parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    drawn = {frozenset((a.source, a.target)): a for a in reversed(projection.arrows)}
    inside = _inside_placed(projection, parsed)
    gaps = [
        *(g for g in parsed.zero_gaps if g.element not in inside),
        *parsed.inside_gaps.get(projection.view, ()),
    ]
    for gap in gaps:
        arrow = drawn.get(frozenset((gap.element, gap.target)))
        if arrow is not None:
            message = f"no room for the arrow {arrow.source} -> {arrow.target}"
            yield _warning(message, gap.span, parsed)


def undrawn_component_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """Only past the limit on drawings is one not made."""
    model = parsed.model
    drawn = {view.id.scope for view in model.views if view.id and view.id.kind is ViewKind.COMPONENTS}
    for container in dict.fromkeys(component.container for component in model.components):
        if container not in drawn:
            message = f"the components of '{container}' are not drawn; {_LIMIT}"
            yield _warning(message, parsed.spans[container], parsed)


def undrawn_container_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    """Only past the limit on drawings is one not made."""
    model = parsed.model
    drawn = {view.id.scope for view in model.views if view.id and view.id.kind is ViewKind.CONTAINERS}
    for system in dict.fromkeys(c.system for c in model.containers if c.system is not None):
        if system not in drawn:
            message = f"the containers of '{system}' are not drawn; {_LIMIT}"
            yield _warning(message, parsed.spans[system], parsed)


def group_warnings(parsed: ParsedDiagram) -> Iterator[DiagramWarning]:
    model = parsed.model
    used = {element.group for element in (*model.persons, *model.systems)}
    for name in model.groups:
        if name not in used:
            message = f'group "{name}" has no people or systems'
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
