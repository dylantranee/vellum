"""What one view shows: the output of ``C4Model.project``, with no sizes or positions."""

from __future__ import annotations

from dataclasses import dataclass

from vellum.domain.model.entities import Container, Element, SoftwareSystem
from vellum.domain.model.values import (
    Color,
    Description,
    ElementId,
    Name,
    Placement,
    Side,
    Technology,
    ViewId,
)


@dataclass(frozen=True)
class ShownBox:
    """``external`` is the turn, from 0, of a system that is external in this
    view, counted over the systems external in any view; None otherwise.
    ``color`` is the inline color, else the theme's, which externals ignore."""

    element: Element
    placement: Placement = Placement()
    color: Color | None = None
    external: int | None = None


@dataclass(frozen=True)
class ShownBoundary:
    """``members`` are the boxes directly inside; those of a boundary nested in
    this one are listed there only, and that one names this as its ``parent``."""

    element: SoftwareSystem | Container
    members: tuple[ElementId, ...] = ()
    parent: ElementId | None = None
    color: Color | None = None


@dataclass(frozen=True)
class ShownGroup:
    """``members`` are the boxes in it, never none."""

    name: Name
    members: tuple[ElementId, ...]


@dataclass(frozen=True)
class ShownArrow:
    """An arrow between two shown boxes, drawn from the relationship at index
    ``relationship`` of ``C4Model.relationships``."""

    relationship: int
    source: ElementId
    target: ElementId
    description: Description
    technology: Technology | None = None
    from_side: Side | None = None
    to_side: Side | None = None


@dataclass(frozen=True)
class Projection:
    """``view`` is None for the implicit view. An outer boundary comes before
    the ones nested in it. Only a landscape has ``groups``, and it has no boundaries."""

    view: ViewId | None
    boxes: tuple[ShownBox, ...]
    boundaries: tuple[ShownBoundary, ...] = ()
    arrows: tuple[ShownArrow, ...] = ()
    groups: tuple[ShownGroup, ...] = ()
