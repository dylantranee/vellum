"""The base error and what a single value can get wrong. Apart from ``errors``, which
imports ``values``, so that values can raise these."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from vellum.domain.model.values import ElementId, ViewId


class ModelError(Exception):
    """``view`` is the drawing a placement in braces is for, None on a declaration."""

    view: ViewId | None = None

    def __init__(self, message: str, element_ids: tuple[ElementId, ...]) -> None:
        super().__init__(message)
        self.element_ids = element_ids


class EmptyText(ModelError):
    def __init__(self, word: str) -> None:
        super().__init__(f"the {word} is empty", ())


class LengthOutOfRange(ModelError):
    def __init__(self, limit: float) -> None:
        super().__init__(f"a length must be from 0 to {limit:g}", ())
        self.limit = limit
