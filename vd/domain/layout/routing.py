"""Orthogonal edge router with label placement."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from vd.domain.layout.geometry import Rect
from vd.domain.layout.problem import LabelWrapper, LayoutEdge
from vd.domain.layout.scene import Routes


class OrthogonalRouter:
    def __init__(self, wrap_label: LabelWrapper) -> None:
        self._wrap_label = wrap_label

    def route(self, placed: Mapping[str, Rect], edges: Sequence[LayoutEdge]) -> Routes:
        """Route ``edges`` between the ``placed`` node rects (also the obstacles)."""
        if not edges:
            return Routes(routes=())
        raise NotImplementedError
