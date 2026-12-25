"""What one view shows, with no sizes or positions."""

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
    """``external`` numbers, from 0, the systems external in any view; None when this one is
    not external here, when ``elsewhere`` is its number in the other views, if it has one.
    Externals ignore ``color``."""

    element: Element
    placement: Placement = Placement()
    color: Color | None = None
    external: int | None = None
    elsewhere: int | None = None


@dataclass(frozen=True)
class ShownBoundary:
    """The boxes of a nested boundary are listed only there; its ``parent`` is this one."""

    element: SoftwareSystem | Container
    members: tuple[ElementId, ...] = ()
    parent: ElementId | None = None
    color: Color | None = None


@dataclass(frozen=True)
class ShownGroup:
    """``members`` is never empty."""

    name: Name
    members: tuple[ElementId, ...]


@dataclass(frozen=True)
class ShownArrow:
    """``relationship`` is an index in ``C4Model.relationships``."""

    relationship: int
    source: ElementId
    target: ElementId
    description: Description
    technology: Technology | None = None
    from_side: Side | None = None
    to_side: Side | None = None


@dataclass(frozen=True)
class Projection:
    """``view`` is None for a drawing that is not one of several. Outer boundaries come before the nested ones.
    Only a landscape has ``groups``, and it has no boundaries. ``centre`` is the system a
    context drawing is about: a view's scope or, with no view and no containers, the first."""

    view: ViewId | None
    boxes: tuple[ShownBox, ...]
    boundaries: tuple[ShownBoundary, ...] = ()
    arrows: tuple[ShownArrow, ...] = ()
    groups: tuple[ShownGroup, ...] = ()
    centre: ElementId | None = None
