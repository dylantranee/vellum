"""Entities of the C4 model."""

from __future__ import annotations

from dataclasses import dataclass

from vellum.domain.model.values import (
    Color,
    ContainerShape,
    Description,
    ElementId,
    Name,
    Side,
    Technology,
)


@dataclass(frozen=True)
class Person:
    id: ElementId
    name: Name
    description: Description | None = None
    color: Color | None = None


@dataclass(frozen=True)
class SoftwareSystem:
    """A software system; drawn as the boundary around its containers."""

    id: ElementId
    name: Name
    description: Description | None = None
    color: Color | None = None


@dataclass(frozen=True)
class Container:
    id: ElementId
    name: Name
    system: ElementId | None = None
    technology: Technology | None = None
    description: Description | None = None
    shape: ContainerShape = ContainerShape.BOX
    color: Color | None = None


@dataclass(frozen=True)
class Relationship:
    source: ElementId
    target: ElementId
    description: Description
    technology: Technology | None = None
    from_side: Side | None = None
    to_side: Side | None = None


Element = Person | SoftwareSystem | Container
