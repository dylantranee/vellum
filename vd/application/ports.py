"""Driven ports. ``TextLayout`` is defined here and nowhere else."""

from __future__ import annotations

from typing import Protocol

from vd.application.dto import ParsedDiagram
from vd.domain.layout.scene import Scene


class ModelSourceParser(Protocol):
    def parse(self, source: str) -> ParsedDiagram:
        """Raises ``SourceError`` for syntax errors and model invariant violations."""
        ...


class SceneRenderer(Protocol):
    def render(self, scene: Scene) -> str:
        """Return a complete SVG document that honours docs/svg-contract.md."""
        ...


class TextLayout(Protocol):
    def measure(self, text: str, font_size: float, bold: bool = False) -> float:
        """Width of ``text`` on one line."""
        ...

    def wrap(
        self, text: str, max_width: float, font_size: float, bold: bool = False
    ) -> list[str]:
        """Greedy word wrap so each line measures <= ``max_width`` (a single
        overlong word stays on its own line)."""
        ...
