"""Model -> Layout translator. Owns sizing: wraps and measures text via ``TextLayout``."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from vellum.application.ports import TextLayout
from vellum.application.wrapping import has_lone_word, wrap_in_company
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
from vellum.domain.model.entities import Component, Container, Person
from vellum.domain.model.projection import Projection, ShownArrow, ShownBoundary, ShownBox, ShownGroup

NAME_SIZE = 20.0
META_SIZE = 13.0
DESC_SIZE = 14.0
LINE_HEIGHT = 1.3
LABEL_SIZE = 13.0
DESC_WRAP = 200.0
MAX_DESC_WRAP = 240.0  # reached only to keep a word from standing alone
MAX_GROWN_PERSON = 240.0  # likewise
MIN_NODE_WIDTH = 160.0
PERSON_COLOR = "#3b7a1e"
CONTAINER_COLOR = "#2f62b8"
SYSTEM_COLOR = "#2f62b8"
COMPONENT_COLOR = "#2f62b8"
GROUP_COLOR = "#444444"
EXTERNAL_COLORS = ("#b35900", "#b8152f", "#7a3e9d", "#0b7285", "#b0247a", "#7a5230")


def _text_block(
    text: TextLayout,
    name: str,
    meta: str | None,
    description: str | None,
    wrap: float = DESC_WRAP,
) -> tuple[TextBlock, float]:
    """Return the block and its widest line."""
    rows: list[tuple[str, str, float, bool]] = [
        (name, "name", NAME_SIZE, True),
    ]
    if meta is not None:
        rows.append((meta, "meta", META_SIZE, False))
    if description:
        for line in wrap_in_company(text, description, wrap, DESC_SIZE):
            rows.append((line, "desc", DESC_SIZE, False))

    lines: list[TextLine] = []
    y = 0.0
    widest = 0.0
    for content, role, size, bold in rows:
        y += size * LINE_HEIGHT
        lines.append(TextLine(content, role, size, bold, baseline=y - size * 0.3))
        widest = max(widest, text.measure(content, size, bold))
    return TextBlock(tuple(lines), Size(widest, y)), widest


def _person_floor(text: TextLayout, projection: Projection) -> float:
    """The width that people share: the smallest at which none of their
    descriptions leaves a word alone, as far as MAX_GROWN_PERSON allows."""
    floor = PERSON_MIN_WIDTH
    for box in projection.boxes:
        if isinstance(box.element, Person) and box.element.description:
            description = box.element.description.value
            width = _desc_width(
                text,
                description,
                floor - 2 * NODE_PADDING,
                MAX_GROWN_PERSON - 2 * NODE_PADDING,
            )
            floor = width + 2 * NODE_PADDING
    return floor


def _desc_width(text: TextLayout, description: str, width: float, limit: float) -> float:
    """``width``, or the first wider one, in 10px steps up to ``limit``, at which
    no word of ``description`` stands alone."""
    wider = width
    while wider <= limit:
        if not has_lone_word(wrap_in_company(text, description, wider, DESC_SIZE)):
            return wider
        wider += 10
    return width


def _person_size(
    text: TextLayout, name: str, description: str | None, floor: float
) -> tuple[float, TextBlock]:
    """Smallest width (from ``floor``, in 10px steps) whose text fits the body."""
    width = floor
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


def _constraints(placement: values.Placement) -> dict[str, AxisConstraint | None]:
    return {"x": _constraint(placement.x), "y": _constraint(placement.y)}


def _color(color: values.Color | None, default: str) -> str:
    return color.value if color is not None else default


def _person_node(
    box: ShownBox, person: Person, text: TextLayout, floor: float
) -> LayoutNode:
    description = person.description.value if person.description else None
    width, block = _person_size(text, person.name.value, description, floor)
    return LayoutNode(
        id=person.id.value,
        kind="person",
        size=Size(width, person_height(width)),
        shape="person",
        color=_color(box.color, PERSON_COLOR),
        text=block,
        **_constraints(box.placement),
    )


def _type_line(kind: str, technology: values.Technology | None) -> str:
    return f"[{kind}: {technology.value}]" if technology else f"[{kind}]"


def _box_node(
    box: ShownBox, text: TextLayout, kind: str, shape: str, meta: str, color: str
) -> LayoutNode:
    element = box.element
    description = element.description.value if element.description else None
    wrap = _desc_width(text, description, DESC_WRAP, MAX_DESC_WRAP) if description else DESC_WRAP
    block, widest = _text_block(text, element.name.value, meta, description, wrap)
    width = max(MIN_NODE_WIDTH, widest + 2 * NODE_PADDING)
    height = body_top(shape) + block.size.h + 2 * NODE_PADDING
    return LayoutNode(
        id=element.id.value,
        kind=kind,
        size=Size(width, height),
        shape=shape,
        color=_color(box.color, color),
        text=block,
        **_constraints(box.placement),
    )


def _node(box: ShownBox, text: TextLayout, person_floor: float) -> LayoutNode:
    element = box.element
    if isinstance(element, Person):
        return _person_node(box, element, text, person_floor)
    if isinstance(element, Container):
        meta = _type_line("Container", element.technology)
        return _box_node(box, text, "container", element.shape.value, meta, CONTAINER_COLOR)
    if isinstance(element, Component):
        meta = _type_line("Component", element.technology)
        return _box_node(box, text, "component", "component", meta, COMPONENT_COLOR)
    if box.external is None:
        return _box_node(box, text, "system", "box", "[Software System]", SYSTEM_COLOR)
    color = EXTERNAL_COLORS[box.external % len(EXTERNAL_COLORS)]
    return _box_node(box, text, "system", "box", "[Software System, External]", color)


def _column(box: ShownBox, view: values.ViewId | None) -> int | None:
    """In a context view: people, then the scope, then everything else."""
    if view is None or view.kind is not values.ViewKind.CONTEXT:
        return None
    if isinstance(box.element, Person):
        return 0
    return 1 if box.element.id == view.scope else 2


def _beside(projection: Projection) -> tuple[str, ...] | None:
    """The people, in a file with no view and in a view of what is inside something."""
    if projection.view is not None and not projection.view.kind.draws_boundary:
        return None
    return tuple(b.element.id.value for b in projection.boxes if isinstance(b.element, Person))


def _boundary(boundary: ShownBoundary, text: TextLayout) -> LayoutBoundary:
    element = boundary.element
    if isinstance(element, Container):
        kind, color = "container", CONTAINER_COLOR
        meta = _type_line("Container", element.technology)
    else:
        kind, color, meta = "system", SYSTEM_COLOR, "[Software System]"
    block, _ = _text_block(text, element.name.value, meta, None)
    return LayoutBoundary(
        id=element.id.value,
        members=tuple(m.value for m in boundary.members),
        color=_color(boundary.color, color),
        text=block,
        parent=boundary.parent.value if boundary.parent else None,
        kind=kind,
    )


def _group(group: ShownGroup, text: TextLayout) -> LayoutBoundary:
    block, _ = _text_block(text, group.name.value, None, None)
    return LayoutBoundary(
        id=f'"{group.name.value}"',
        members=tuple(m.value for m in group.members),
        color=GROUP_COLOR,
        text=block,
        kind="group",
    )


def _edge(arrow: ShownArrow) -> LayoutEdge:
    return LayoutEdge(
        source=arrow.source.value,
        target=arrow.target.value,
        label=(arrow.description.value,)
        + ((f"[{arrow.technology.value}]",) if arrow.technology else ()),
        from_side=Side(arrow.from_side.value) if arrow.from_side else None,
        to_side=Side(arrow.to_side.value) if arrow.to_side else None,
    )


def to_layout_problem(projection: Projection, text: TextLayout) -> LayoutProblem:
    floor = _person_floor(text, projection)
    return LayoutProblem(
        nodes=tuple(
            replace(_node(box, text, floor), column=_column(box, projection.view))
            for box in projection.boxes
        ),
        boundaries=(
            *(_boundary(b, text) for b in projection.boundaries),
            *(_group(g, text) for g in projection.groups),
        ),
        edges=tuple(_edge(arrow) for arrow in projection.arrows),
        grouped=projection.view is not None,
        beside=_beside(projection),
    )


def label_wrapper(text: TextLayout) -> LabelWrapper:
    """Wrap each label paragraph to ``max_width`` into one block of label lines."""

    def wrap(paragraphs: Sequence[str], max_width: float) -> TextBlock:
        lines: list[TextLine] = []
        y = 0.0
        widest = 0.0
        for paragraph in paragraphs:
            for content in wrap_in_company(text, paragraph, max_width, LABEL_SIZE):
                y += LABEL_SIZE * LINE_HEIGHT
                lines.append(
                    TextLine(content, "label", LABEL_SIZE, False, baseline=y - LABEL_SIZE * 0.3)
                )
                widest = max(widest, text.measure(content, LABEL_SIZE))
        return TextBlock(tuple(lines), Size(widest, y))

    return wrap
