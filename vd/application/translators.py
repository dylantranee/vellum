"""Model -> Layout translator. Owns sizing: wraps and measures text via ``TextLayout``."""

from __future__ import annotations

from vd.application.ports import TextLayout
from vd.domain.layout.problem import LayoutProblem
from vd.domain.model.c4model import C4Model


def to_layout_problem(model: C4Model, text: TextLayout) -> LayoutProblem:
    raise NotImplementedError
