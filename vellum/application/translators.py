"""Model -> Layout translator. Owns sizing: wraps and measures text via ``TextLayout``."""

from __future__ import annotations

from collections.abc import Sequence

from vellum.application.ports import TextLayout
from vellum.domain.layout.geometry import Side, Size
from vellum.domain.layout.metrics import (
    NODE_PADDING,
    PERSON_MIN_WIDTH,
    body_top,
    person_height,
    person_text_area,
)
from vellum.domain.layout.problem import (
    AbsoluteConstraint,
    AlignedConstraint,
    Alignment,
    Axis,
    AxisConstraint,
    Direction,
    DirectionalConstraint,
    LabelWrapper,
    LayoutBoundary,
    LayoutEdge,
    LayoutNode,
    LayoutProblem,
    TextBlock,
    TextLine,
)
from vellum.domain.model import values
from vellum.domain.model.c4model import C4Model

NAME_SIZE = 20.0
META_SIZE = 13.0
DESC_SIZE = 14.0
LINE_HEIGHT = 1.3
LABEL_SIZE = 13.0
DESC_WRAP = 200.0
MIN_NODE_WIDTH = 160.0
PERSON_COLOR = "#3b7a1e"
CONTAINER_COLOR = "#2f62b8"
SYSTEM_COLOR = "#2f62b8"


def _text_block(
    text: TextLayout,
    name: str,
    meta: str,
    description: str | None,
    wrap: float = DESC_WRAP,
) -> tuple[TextBlock, float]:
    """Return the block and its widest line."""
    rows: list[tuple[str, str, float, bool]] = [
        (name, "name", NAME_SIZE, True),
        (meta, "meta", META_SIZE, False),
    ]
    if description:
        for line in text.wrap(description, wrap, DESC_SIZE):
            rows.append((line, "desc", DESC_SIZE, False))

    lines: list[TextLine] = []
    y = 0.0
    widest = 0.0
    for content, role, size, bold in rows:
        y += size * LINE_HEIGHT
        lines.append(TextLine(content, role, size, bold, baseline=y - size * 0.3))
        widest = max(widest, text.measure(content, size, bold))
    return TextBlock(tuple(lines), Size(widest, y)), widest


def _person_size(
    text: TextLayout, name: str, description: str | None
) -> tuple[float, TextBlock]:
    """Smallest width (from PERSON_MIN_WIDTH, in 10px steps) whose text fits the body."""
    width = PERSON_MIN_WIDTH
    while True:
        inner = width - 2 * NODE_PADDING
        block, widest = _text_block(text, name, "[Person]", description, wrap=inner)
        top, bottom = person_text_area(width)
        if widest <= inner and block.size.h <= bottom - top:
            return width, block
        width += 10


def _constraint(placement: values.AxisPlacement | None) -> AxisConstraint | None:
    if isinstance(placement, values.Directional):
        return DirectionalConstraint(
            Direction(placement.direction.value), placement.target.value, placement.gap.value
        )
    if isinstance(placement, values.Aligned):
        return AlignedConstraint(Alignment(placement.alignment.value), placement.target.value)
    if isinstance(placement, values.Absolute):
        return AbsoluteConstraint(Axis(placement.axis.value), placement.value.value)
    return None


def _constraints(m: C4Model, id: values.ElementId) -> dict[str, AxisConstraint | None]:
    placement = m.placement_of(id)
    return {"x": _constraint(placement.x), "y": _constraint(placement.y)}


def _color(model: C4Model, id: values.ElementId, default: str) -> str:
    color = model.color_of(id)
    return color.value if color is not None else default


def to_layout_problem(model: C4Model, text: TextLayout) -> LayoutProblem:
    nodes: list[LayoutNode] = []
    for person in model.persons:
        description = person.description.value if person.description else None
        width, block = _person_size(text, person.name.value, description)
        height = person_height(width)
        nodes.append(
            LayoutNode(
                id=person.id.value,
                kind="person",
                size=Size(width, height),
                shape="person",
                color=_color(model, person.id, PERSON_COLOR),
                text=block,
                **_constraints(model, person.id),
            )
        )
    for container in model.containers:
        description = container.description.value if container.description else None
        meta = (
            f"[Container: {container.technology.value}]"
            if container.technology
            else "[Container]"
        )
        shape = container.shape.value
        block, widest = _text_block(text, container.name.value, meta, description)
        width = max(MIN_NODE_WIDTH, widest + 2 * NODE_PADDING)
        height = body_top(shape) + block.size.h + 2 * NODE_PADDING
        nodes.append(
            LayoutNode(
                id=container.id.value,
                kind="container",
                size=Size(width, height),
                shape=shape,
                color=_color(model, container.id, CONTAINER_COLOR),
                text=block,
                **_constraints(model, container.id),
            )
        )
    boundaries = []
    for system in model.systems:
        members = tuple(
            c.id.value for c in model.containers if c.system == system.id
        )
        block, _ = _text_block(text, system.name.value, "[Software System]", None)
        boundaries.append(
            LayoutBoundary(
                id=system.id.value,
                members=members,
                color=_color(model, system.id, SYSTEM_COLOR),
                text=block,
            )
        )
    edges = tuple(
        LayoutEdge(
            source=r.source.value,
            target=r.target.value,
            label=(r.description.value,)
            + ((f"[{r.technology.value}]",) if r.technology else ()),
            from_side=Side(r.from_side.value) if r.from_side else None,
            to_side=Side(r.to_side.value) if r.to_side else None,
        )
        for r in model.relationships
    )
    return LayoutProblem(nodes=tuple(nodes), boundaries=tuple(boundaries), edges=edges)


def label_wrapper(text: TextLayout) -> LabelWrapper:
    """Wrap each label paragraph to ``max_width`` into one block of label lines."""

    def wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
        lines: list[TextLine] = []
        y = 0.0
        widest = 0.0
        for paragraph in paragraphs:
            for content in text.wrap(paragraph, max_width, LABEL_SIZE):
                y += LABEL_SIZE * LINE_HEIGHT
                lines.append(
                    TextLine(content, "label", LABEL_SIZE, False, baseline=y - LABEL_SIZE * 0.3)
                )
                widest = max(widest, text.measure(content, LABEL_SIZE))
        return TextBlock(tuple(lines), Size(widest, y))

    return wrap
